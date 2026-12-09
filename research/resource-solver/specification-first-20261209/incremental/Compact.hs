{-# LANGUAGE BangPatterns #-}
module Compact (main) where
import qualified Main as Spec
import qualified Incremental as I
import qualified Data.Map.Strict as M
import qualified Data.Set as S
import Data.Bits
import Data.Word (Word32)
import Data.List (foldl',sortOn)
import Control.Exception (evaluate)
import GHC.Clock (getMonotonicTimeNSec)
import System.CPUTime (getCPUTime)
import System.Environment (getArgs)
import Text.Printf (printf)

type Mask=Word32
type Delta= Integer -> Spec.Claim -> Integer -> Spec.Claim -> Bool
fieldComparisons :: [(String,Delta)]
fieldComparisons=
 [("owner",same Spec.cOwner),("expected_owner",same Spec.cExpectedOwner)
 ,("payer",same Spec.cPayer),("expected_payer",same Spec.cExpectedPayer)
 ,("caller",same Spec.cCaller),("project",same Spec.cProject),("route",same Spec.cRoute)
 ,("funding",same Spec.cFunding),("price_known",same Spec.cPrice)
 ,("observed_at",same Spec.cObserved),("ttl",same Spec.cTTL)
 ,("unit",same Spec.cUnit),("expected_unit",same Spec.cExpectedUnit)
 ,("balance",same Spec.cBalance),("amount",same Spec.cAmount)
 ,("now",\t _ u _ -> t/=u)]
 where same f _ c _ d=f c/=f d
fieldBits :: M.Map String Mask
fieldBits=M.fromList [(n,bit i)|(i,(n,_))<-zip [0..] fieldComparisons]
comparisons :: [(Mask,Delta)]
comparisons=[(fieldBits M.! n,d)|(n,d)<-fieldComparisons]
compiled :: I.Mode -> [(String,Mask,Mask,Spec.Eval Bool)]
compiled mode=
 [(name,bit i,foldl' (.|.) 0 [fieldBits M.! k|k<-ds],e)
 |(i,(name,e))<-zip [0..] (sortOn fst I.rules)
 ,let allDs=I.deps M.! name
 ,let ds=if mode==I.MissingAmount && name=="balance" then filter(/="amount")allDs
         else if mode==I.MissingClock && name=="expiry" then filter(/="now")allDs else allDs]
data Row=Row String Spec.Claim Mask
data Cache=Cache [String] Integer (M.Map String Row)

reasons :: [(String,Mask,Mask,Spec.Eval Bool)] -> Mask -> [String]
reasons rs mask=[n|(n,b,_,_)<-rs,mask .&. b/=0]
evalRules :: [(String,Mask,Mask,Spec.Eval Bool)] -> Integer -> Spec.Claim -> Mask -> Mask -> (Mask,Int)
evalRules rs t c dirty initial=foldl' update (initial,0) rs
 where update (!mask,!count) (_,b,d,e)
        | d .&. dirty==0 = (mask,count)
        | otherwise = (if Spec.runEval e t c then mask .&. complement b else mask .|. b,count+1)
allFields :: Mask
allFields=foldl' (.|.) 0 (M.elems fieldBits)
compactFull :: I.Snapshot -> (I.Result,Int)
compactFull s
 | not(I.valid s)=(I.Invalid,0)
 | otherwise=(I.Valid(M.fromList [(Spec.cMeter c,reasons rs (fst(evalRules rs (I.now s)c allFields 0)))|(_,c)<-I.members s]), length rs*length(I.members s))
 where rs=compiled I.Intact

step :: I.Mode -> Maybe Cache -> I.Snapshot -> (Maybe Cache,I.Result,Int)
step mode old s
 | not(I.valid s)=(Nothing,I.Invalid,0)
 | otherwise=(Just(Cache(I.context s)(I.now s) rows),I.Valid(M.map (\(Row _ _ b)->reasons rs b) rows),count)
 where
 rs=compiled mode
 (oldTime,oldRows)=case old of
  Just(Cache ctx t r)|ctx==I.context s && t<=I.now s ->(t,r)
  _->(I.now s,M.empty)
 (updated,count)=foldl' update(M.empty,0)(I.members s)
 rows=if mode==I.RetainRemoved then M.union updated oldRows else updated
 update (!acc,!k) (prov,c)=
  let key=Spec.cMeter c
      (dirty,prior)=case M.lookup key oldRows of
       Just(Row p oldC oldMask)|p==prov||mode==I.MissingProvenance ->
        (foldl' (\m (b,f)->if f oldTime oldC (I.now s)c then m .|. b else m) 0 comparisons,oldMask)
       _->(allFields,0)
      (!mask,!n)=evalRules rs (I.now s)c dirty prior
  in (M.insert key(Row prov c mask)acc,k+n)

check :: I.Mode -> IO ()
check mode=do
 let keys=M.keysSet fieldBits
     derived=S.fromList(concat(M.elems I.deps))
 if keys/=derived || M.size fieldBits/=length fieldComparisons || length I.rules>32 then fail "incomplete bit mapping" else go Nothing I.fixture
 where
 go _ []=pure()
 go prev ((name,s,expected,n):xs)=do
  let (cache,result,k)=step mode prev s
  if result/=expected || fst(compactFull s)/=expected || I.plain s/=expected || k/=n
   then fail("BEHAVIOR "++name++" expected "++show(expected,n)++" got "++show(result,k))
   else do putStrLn("CASE "++name++" "++show k);go cache xs

runFull :: [I.Snapshot] -> (Int,Int)
runFull=foldl' (\(!n,!k)s->let(r,c)=compactFull s in(n+I.score r,k+c))(0,0)
runInc :: [I.Snapshot] -> (Int,Int)
runInc xs=let(_,n,k)=foldl'(\(!prev,!a,!b)s->let(next,r,c)=step I.Intact prev s in(next,a+I.score r,b+c))(Nothing,0,0)xs in(n,k)
checkHistory :: [I.Snapshot] -> IO ()
checkHistory=go Nothing
 where
 go _ []=pure()
 go prev(s:ss)=do
  let(next,r,_)=step I.Intact prev s
  if r/=fst(compactFull s)||r/=I.plain s||r/=fst(I.full s) then fail "history parity" else go next ss

{-# NOINLINE timed #-}
timed :: String -> [I.Snapshot] -> IO (Double,Double,Int,Int)
timed method xs=do
 I.forceInput xs
 start<-getMonotonicTimeNSec;cpu<-getCPUTime
 let(v,k)=case method of
      "generic-full"->I.runFull xs
      "generic-incremental"->I.runInc xs
      "compact-full"->runFull xs
      "compact-incremental"->runInc xs
      _->error "unknown method"
 !_ <-evaluate(v+k)
 endCpu<-getCPUTime;end<-getMonotonicTimeNSec
 pure(fromIntegral(end-start)/1e6,fromIntegral(endCpu-cpu)/1e9,v,k)
bench :: IO ()
bench=mapM_ work[(n,k)|n<-[3,30,300],k<-["unchanged","sparse","clock","dense","global"]]
 where
 methods=["generic-full","generic-incremental","compact-full","compact-incremental"]
 work(n,k)=do
  let count=if n==300 then 100 else 300
  checkHistory(I.history n count k)
  mapM_(\i->mapM_(\m->do
    let tag s=case I.context s of
          x:rest -> s{I.context=(x++":"++show i++":"++m):rest}
          [] -> s
        xs=map tag(I.history n count k)
    (wall,cpu,v,c)<-timed m xs
    printf "MEASURE,%d,%s,%d,%s,%d,%.6f,%.6f,%d,%d\n" n k (i::Int)m count wall cpu v c
    )(take 4(drop(i`mod`4)(cycle methods))))[0..6]
main :: IO ()
main=do
 args<-getArgs
 case args of
  ["test"]->check I.Intact
  ["mutate-amount"]->check I.MissingAmount
  ["mutate-clock"]->check I.MissingClock
  ["mutate-provenance"]->check I.MissingProvenance
  ["mutate-remove"]->check I.RetainRemoved
  ["bench"]->bench
  _->fail "unknown mode"

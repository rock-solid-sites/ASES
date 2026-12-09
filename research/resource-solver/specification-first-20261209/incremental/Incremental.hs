{-# LANGUAGE BangPatterns #-}
module Incremental (main) where
import qualified Main as Spec
import qualified Data.Map.Strict as M
import qualified Data.Set as S
import Data.List (foldl',sort)
import Control.Exception (evaluate)
import System.CPUTime (getCPUTime)
import GHC.Clock (getMonotonicTimeNSec)
import System.Environment (getArgs)
import Text.Printf (printf)

data Snapshot = Snapshot
  { context :: [String], now :: Integer
  , members :: [(String, Spec.Claim)]
  } deriving Show

type Reasons = M.Map String [String]
data Result = Invalid | Valid Reasons deriving (Eq,Show)
data Row = Row String (M.Map String String) (M.Map String Bool)
data Cache = Cache [String] Integer (M.Map String Row)
data Mode = Intact | MissingAmount | MissingClock | MissingProvenance | RetainRemoved deriving (Eq,Show)

rules :: [(String, Spec.Eval Bool)]
rules = Spec.extended
deps :: M.Map String [String]
deps = M.fromList [(n,Spec.dependencies d) | (n,d) <- Spec.extended :: [(String,Spec.Deps Bool)]]

-- Exact encoding for the bounded, normalized fixture domain. No hash collision
-- or implicit null-to-zero conversion. All values supplied by immutable input.
fields :: Integer -> Spec.Claim -> M.Map String String
fields t c = M.fromList
 [("owner",show (Spec.cOwner c)),("expected_owner",show (Spec.cExpectedOwner c))
 ,("payer",show (Spec.cPayer c)),("expected_payer",show (Spec.cExpectedPayer c))
 ,("caller",show (Spec.cCaller c)),("project",show (Spec.cProject c))
 ,("route",show (Spec.cRoute c)),("funding",show (Spec.cFunding c))
 ,("price_known",show (Spec.cPrice c)),("observed_at",show (Spec.cObserved c))
 ,("ttl",show (Spec.cTTL c)),("unit",show (Spec.cUnit c))
 ,("expected_unit",show (Spec.cExpectedUnit c)),("balance",show (Spec.cBalance c))
 ,("amount",show (Spec.cAmount c)),("now",show t)]

valid :: Snapshot -> Bool
valid s = length (context s)==5 && all (not.null) (context s) &&
 not (null (members s)) && all (\(p,c)->not(null p)&&not(null(Spec.cMeter c))) (members s)
 && S.size (S.fromList [Spec.cMeter c | (_,c)<-members s])==length(members s)

full :: Snapshot -> (Result,Int)
full s
 | not(valid s) = (Invalid,0)
 | otherwise = (Valid (M.fromList [(Spec.cMeter c,sort [n | (n,e)<-rules, not(Spec.runEval e (now s) c)]) | (_,c)<-members s]), length rules*length(members s))

plain :: Snapshot -> Result
plain s
 | not(valid s) = Invalid
 | otherwise = Valid (M.fromList [(Spec.cMeter c,sort (reasons c))|(_,c)<-members s])
 where
 reasons c = [n | (n,ok)<-
  [("owner",Spec.cOwner c==Spec.cExpectedOwner c),("payer",Spec.cPayer c==Spec.cExpectedPayer c)
  ,("caller",Spec.cCaller c==Just 1),("project",Spec.cProject c==Just 1)
  ,("route",Spec.cRoute c==Just 1),("funding",Spec.cFunding c==Just 1)
  ,("price",Spec.cPrice c==Just 1),("expiry",Spec.cObserved c<=now s && now s<Spec.cObserved c+Spec.cTTL c)
  ,("unit",Spec.cUnit c==Spec.cExpectedUnit c),("balance",maybe False (>=Spec.cAmount c) (Spec.cBalance c))
  ,("positive_amount",Spec.cAmount c>0)],not ok]

step :: Mode -> Maybe Cache -> Snapshot -> (Maybe Cache,Result,Int)
step mode previous s
 | not(valid s) = (Nothing,Invalid,0)
 | otherwise = (Just(Cache(context s)(now s) rows),Valid (M.map failNames rows),count)
 where
 old = case previous of
  Just(Cache ctx t xs) | ctx==context s && t<=now s -> xs
  _ -> M.empty
 (newRows,count) = foldl' update (M.empty,0) (members s)
 rows = if mode==RetainRemoved then M.union newRows old else newRows
 failNames (Row _ _ answers)=[n | (n,ok)<-M.toAscList answers,not ok]
 update (!acc,!total) (prov,c) =
  let f=fields(now s)c
      prior=M.lookup(Spec.cMeter c) old
      (before,ans)=case prior of
       Just(Row p fs a) | p==prov || mode==MissingProvenance -> (fs,a)
       _ -> (M.empty,M.empty)
      changed=S.fromList [k | (k,v)<-M.toList f,M.lookup k before/=Just v]
      needs n = let ds=deps M.! n
                    ds'=if mode==MissingAmount && n=="balance" then filter(/="amount")ds
                        else if mode==MissingClock && n=="expiry" then filter(/="now")ds else ds
                in M.notMember n ans || any (`S.member` changed) ds'
      (answers,k)=foldl' (\(!a,!k0)(n,e)->
        if needs n then let !v=Spec.runEval e (now s)c in (M.insert n v a,k0+1)
        else (a,k0)) (ans,0) rules
  in (M.insert(Spec.cMeter c)(Row prov f answers)acc,total+k)

claim :: Int -> Spec.Claim
claim i = Spec.Claim ("m"++show i) "a" "a" "p" "p" (Just 1)(Just 1)(Just 1)(Just 1)(Just 1) 990 11 "u" "u" (Just 100) 20
base :: Int -> Snapshot
base n=Snapshot ["source","producer","schema","policy","scope"] 1000 [("account:a:period:1",claim i)|i<-[1..n]]
edit :: Int -> (Spec.Claim->Spec.Claim) -> Snapshot -> Snapshot
edit i f s=s{members=[(p,if Spec.cMeter c=="m"++show i then f c else c)|(p,c)<-members s]}
provenance :: Snapshot -> Snapshot
provenance s=s{members=[(if Spec.cMeter c=="m1" then "account:a:period:2" else p,c)|(p,c)<-members s]}
label :: [(String,[String])] -> Result
label=Valid . M.fromList . map (\(k,v)->(k,sort v))
ok3 :: Result
ok3=label [("m1",[]),("m2",[]),("m3",[])]
fixture :: [(String,Snapshot,Result,Int)]
fixture=
 let b=base 3
     a=edit 1 (\c->c{Spec.cBalance=Just 19}) b
     q=edit 1 (\c->c{Spec.cAmount=101}) b
     tick=q{now=1001}
     restore=b{now=1000}
     unknown=edit 1 (\c->c{Spec.cCaller=Nothing}) restore
     pr=provenance unknown
     rev=pr{context=["source","producer","schema","policy2","scope"]}
     schema=rev{context=["source","producer","schema2","policy2","scope"]}
     scope=schema{context=["source","producer","schema2","policy2","scope2"]}
     src=scope{context=["source2","producer","schema2","policy2","scope2"]}
     added=src{members=members src++[("new",claim 4)]}
     removed=added{members=filter ((/="m1").Spec.cMeter.snd) (members added)}
     dup=removed{members=head(members removed):members removed}
     missing=removed{context=["","producer","schema2","policy2","scope2"]}
 in [("cold",b,ok3,33),("unchanged",b,ok3,0)
    ,("balance",a,label[("m1",["balance"]),("m2",[]),("m3",[])],1)
    ,("amount_restore_balance",q,label[("m1",["balance"]),("m2",[]),("m3",[])],2)
    ,("amount_only",b,ok3,2)
    ,("amount_again",q,label[("m1",["balance"]),("m2",[]),("m3",[])],2)
    ,("exact_expiry",tick,label[("m1",["balance","expiry"]),("m2",["expiry"]),("m3",["expiry"])],3)
    ,("clock_rollback",restore,ok3,33)
    ,("unknown",unknown,label[("m1",["caller"]),("m2",[]),("m3",[])],1)
    ,("provenance",pr,label[("m1",["caller"]),("m2",[]),("m3",[])],11)
    ,("policy",rev,label[("m1",["caller"]),("m2",[]),("m3",[])],33)
    ,("schema",schema,label[("m1",["caller"]),("m2",[]),("m3",[])],33)
    ,("scope",scope,label[("m1",["caller"]),("m2",[]),("m3",[])],33)
    ,("source",src,label[("m1",["caller"]),("m2",[]),("m3",[])],33)
    ,("add",added,label[("m1",["caller"]),("m2",[]),("m3",[]),("m4",[])],11)
    ,("reorder",added{members=reverse(members added)},label[("m1",["caller"]),("m2",[]),("m3",[]),("m4",[])],0)
    ,("remove",removed,label[("m2",[]),("m3",[]),("m4",[])],0)
    ,("duplicate",dup,Invalid,0),("recover",removed,label[("m2",[]),("m3",[]),("m4",[])],33)
    ,("missing_context",missing,Invalid,0),("empty",removed{members=[]},Invalid,0)
    ,("recover_empty",removed,label[("m2",[]),("m3",[]),("m4",[])],33)
    ,("missing_provenance",removed{members=map (\(p,c)->(if Spec.cMeter c=="m2" then "" else p,c))(members removed)},Invalid,0)
    ,("recover_provenance",removed,label[("m2",[]),("m3",[]),("m4",[])],33)
    ,("replace_member",removed{members=filter ((/="m2").Spec.cMeter.snd)(members removed)++[("replacement",claim 5)]},label[("m3",[]),("m4",[]),("m5",[])],11)]

checkFixture :: Mode -> IO ()
checkFixture mode=go Nothing fixture
 where
 go _ []=pure()
 go old ((name,s,expected,n):xs)=do
  let (cache,result,k)=step mode old s
  if result/=expected || full s/=(expected,if expected==Invalid then 0 else 11*length(members s)) || plain s/=expected || k/=n
   then fail ("BEHAVIOR "++name++" expected "++show(expected,n)++" got "++show(result,k))
   else do putStrLn("CASE "++name++" "++show k);go cache xs

-- Reproducible changing inputs; not an independent exhaustive oracle.
history :: Int -> Int -> String -> [Snapshot]
history n count kind=take count(scanl update (base n) [1..])
 where
 update s i=case kind of
  "unchanged"->s
  "sparse"->edit (1+i`mod`n) (\c->c{Spec.cBalance=Just(if even i then 10 else 100)}) s
  "clock"->s{now=now s+1}
  "dense"->s{members=[(p,c{Spec.cAmount=if even i then 0 else 20,Spec.cCaller=Just(if even i then 0 else 1),Spec.cBalance=Just(if even i then 10 else 100)})|(p,c)<-members s]}
  "global"->s{context=[show i,"producer","schema","policy","scope"]}
  _->error "unknown history"

-- Force the full diagnostic output in both paths; no serialization in measured path.
score :: Result -> Int
score Invalid=1
score (Valid m)=M.foldlWithKey' (\n k rs->n+length k+sum(map length rs)) 0 m
forceInput :: [Snapshot] -> IO ()
forceInput xs=do _<-evaluate(sum [length(show s)|s<-xs]);pure()
runFull :: [Snapshot] -> (Int,Int)
runFull=foldl' (\(!n,!k)s->let (r,c)=full s in (n+score r,k+c)) (0,0)
runInc :: [Snapshot] -> (Int,Int)
runInc xs=let (_,n,k)=foldl' (\(!prev,!a,!b)s->let (next,r,c)=step Intact prev s in (next,a+score r,b+c)) (Nothing,0,0) xs in (n,k)
checkHistory :: [Snapshot] -> IO ()
checkHistory=go Nothing
 where
 go _ []=pure()
 go prev (s:ss)=do
  let (next,r,_)=step Intact prev s
  if r/=fst(full s) || r/=plain s then fail "history parity" else go next ss

-- NOINLINE and separate calls on freshly constructed per-run snapshots avoid
-- sharing the evaluated result across timings. Force inputs outside interval.
{-# NOINLINE timed #-}
timed :: String -> [Snapshot] -> IO (Double,Double,Int,Int)
timed method xs=do
 forceInput xs
 start<-getMonotonicTimeNSec; cpu<-getCPUTime
 let (v,k)=if method=="full" then runFull xs else runInc xs
 !_ <-evaluate(v+k)
 endCpu<-getCPUTime;end<-getMonotonicTimeNSec
 pure(fromIntegral(end-start)/1e6,fromIntegral(endCpu-cpu)/1e9,v,k)

benchmark :: IO ()
benchmark=mapM_ work [(n,k)|n<-[3,30,300],k<-["unchanged","sparse","clock","dense","global"]]
 where
 work (n,k)=do
  let count=if n==300 then 100 else 300
  checkHistory(history n count k)
  mapM_ (\i->mapM_ (\m->do
    -- A unique but semantically irrelevant source tag per repetition and method;
    -- avoids shared pure results; same sequence of changes in both arms.
    let tag s=case context s of
          x:rest -> s{context=(x++":"++show i++":"++m):rest}
          [] -> s
        xs=map tag (history n count k)
    (wall,cpu,v,c)<-timed m xs
    printf "MEASURE,%d,%s,%d,%s,%d,%.6f,%.6f,%d,%d\n" n k (i::Int) m count wall cpu v c
    ) (if even i then ["full","incremental"] else ["incremental","full"])) [0..6]
main :: IO ()
main=do
 args<-getArgs
 case args of
  ["test"]->checkFixture Intact
  ["mutate-amount"]->checkFixture MissingAmount
  ["mutate-clock"]->checkFixture MissingClock
  ["mutate-provenance"]->checkFixture MissingProvenance
  ["mutate-remove"]->checkFixture RetainRemoved
  ["bench"]->benchmark
  _->fail "unknown mode"

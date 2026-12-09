-- A typed, local experimental algebra, not a general IR or production gate.
module Main where

import Data.List (intercalate, nub, sort)
import System.Environment (getArgs)

data Claim = Claim
  { cMeter :: String, cOwner :: String, cExpectedOwner :: String
  , cPayer :: String, cExpectedPayer :: String
  , cCaller :: Maybe Integer, cProject :: Maybe Integer
  , cRoute :: Maybe Integer, cFunding :: Maybe Integer, cPrice :: Maybe Integer
  , cObserved :: Integer, cTTL :: Integer
  , cUnit :: String, cExpectedUnit :: String
  , cBalance :: Maybe Integer, cAmount :: Integer
  } deriving (Read, Show)

-- A field's projection and its relational identity travel together.
data Field a = Field String (Claim -> a)

owner, expectedOwner, payer, expectedPayer, unit, expectedUnit :: Field String
owner = Field "owner" cOwner
expectedOwner = Field "expected_owner" cExpectedOwner
payer = Field "payer" cPayer
expectedPayer = Field "expected_payer" cExpectedPayer
unit = Field "unit" cUnit
expectedUnit = Field "expected_unit" cExpectedUnit

caller, project, route, funding, price, balance :: Field (Maybe Integer)
caller = Field "caller" cCaller
project = Field "project" cProject
route = Field "route" cRoute
funding = Field "funding" cFunding
price = Field "price_known" cPrice
balance = Field "balance" cBalance

observed, ttl, amount :: Field Integer
observed = Field "observed_at" cObserved
ttl = Field "ttl" cTTL
amount = Field "amount" cAmount

-- Multiple interpretations of typed predicates, all on a bounded normalized domain.
-- Nullable numeric facts can only be qualified through explicit operations.
class Algebra f where
  field :: Field a -> f a
  clock :: f Integer
  int :: Integer -> f Integer
  same :: f String -> f String -> f Bool
  one :: f (Maybe Integer) -> f Bool
  le :: f Integer -> f Integer -> f Bool
  lt :: f Integer -> f Integer -> f Bool
  add :: f Integer -> f Integer -> f Integer
  covers :: f (Maybe Integer) -> f Integer -> f Bool
  both :: f Bool -> f Bool -> f Bool

-- This is the specification shared by the interpretations.
rules :: Algebra f => [(String, f Bool)]
rules =
  [ ("owner", same (field owner) (field expectedOwner))
  , ("payer", same (field payer) (field expectedPayer))
  , ("caller", one (field caller))
  , ("project", one (field project))
  , ("route", one (field route))
  , ("funding", one (field funding))
  , ("price", one (field price))
  , ("expiry", both (le (field observed) clock)
                    (lt clock (add (field observed) (field ttl))))
  , ("unit", same (field unit) (field expectedUnit))
  , ("balance", covers (field balance) (field amount))
  ]

-- Requirement extension: only this specification changes. No new interpreter.
extended :: Algebra f => [(String, f Bool)]
extended = rules ++ [("positive_amount", lt (int 0) (field amount))]

noCaller :: Algebra f => [(String, f Bool)]
noCaller = filter ((/= "caller") . fst) rules

inclusive :: Algebra f => [(String, f Bool)]
inclusive = map change rules
  where
    change (name, expr)
      | name == "expiry" = (name, both (le (field observed) clock)
                                     (le clock (add (field observed) (field ttl))))
      | otherwise = (name, expr)

newtype Eval a = Eval { runEval :: Integer -> Claim -> a }
liftE :: (a -> b -> c) -> Eval a -> Eval b -> Eval c
liftE op (Eval a) (Eval b) = Eval (\t c -> op (a t c) (b t c))

instance Algebra Eval where
  field (Field _ get) = Eval (\_ c -> get c)
  clock = Eval (\t _ -> t)
  int n = Eval (\_ _ -> n)
  same = liftE (==)
  one (Eval a) = Eval (\t c -> a t c == Just 1)
  le = liftE (<=)
  lt = liftE (<)
  add = liftE (+)
  covers = liftE (\b n -> maybe False (>= n) b)
  both = liftE (&&)

newtype SQL a = SQL { render :: String }
bin :: String -> SQL a -> SQL b -> SQL c
bin op (SQL a) (SQL b) = SQL ("(" ++ a ++ " " ++ op ++ " " ++ b ++ ")")

instance Algebra SQL where
  field (Field name _) = SQL name
  clock = SQL ":now"
  int n = SQL (show n)
  same = bin "="
  one a = bin "IS" a (SQL "1")
  le = bin "<="
  lt = bin "<"
  add = bin "+"
  covers a b = SQL ("COALESCE(" ++ render (bin ">=" a b :: SQL Bool) ++ ",0)")
  both = bin "AND"

newtype Deps a = Deps { dependencies :: [String] }
combineD :: Deps a -> Deps b -> Deps c
combineD (Deps a) (Deps b) = Deps (sort (nub (a ++ b)))

instance Algebra Deps where
  field (Field name _) = Deps [name]
  clock = Deps ["now"]
  int _ = Deps []
  same = combineD
  one (Deps a) = Deps a
  le = combineD
  lt = combineD
  add = combineD
  covers = combineD
  both = combineD

-- Plain ordinary Haskell comparator, independently written against the contract.
plain :: Integer -> Claim -> Bool
plain t c =
  cOwner c == cExpectedOwner c &&
  cPayer c == cExpectedPayer c &&
  all (== Just 1) [cCaller c,cProject c,cRoute c,cFunding c,cPrice c] &&
  cObserved c <= t && t < cObserved c + cTTL c &&
  cUnit c == cExpectedUnit c && maybe False (>= cAmount c) (cBalance c)

query :: [(String, SQL Bool)] -> String
query rs =
  "SELECT case_id, CASE WHEN COUNT(*) > 0 AND SUM(CASE WHEN " ++
  render (foldr1 both (map snd rs)) ++
  " THEN 0 ELSE 1 END)=0 THEN 1 ELSE 0 END AS eligible " ++
  "FROM claims GROUP BY case_id ORDER BY case_id"

reasons :: [(String, Eval Bool)] -> Integer -> [Claim] -> [String]
reasons rs t cs =
  if null cs then ["empty_bundle"] else
  [name | (name, e) <- rs, not (all (runEval e t) cs)]

evaluateRows :: [(String, Eval Bool)] -> IO ()
evaluateRows rs = do
  input <- getContents
  mapM_ (print . reasons rs 1000 . read) (lines input)

dependencyRows :: [(String, Deps Bool)] -> IO ()
dependencyRows rs = mapM_ (\(name, e) -> putStrLn (name ++ "\t" ++ intercalate "," (dependencies e))) rs

main :: IO ()
main = do
  args <- getArgs
  case args of
    ["evaluate"] -> evaluateRows rules
    ["evaluate-extended"] -> evaluateRows extended
    ["plain"] -> do
      input <- getContents
      mapM_ (print . (\cs -> not (null cs) && all (plain 1000) cs) . (read :: String -> [Claim])) (lines input)
    ["sql"] -> putStrLn (query rules)
    ["sql-extended"] -> putStrLn (query extended)
    ["sql-no-caller"] -> putStrLn (query noCaller)
    ["sql-inclusive"] -> putStrLn (query inclusive)
    ["dependencies"] -> dependencyRows rules
    ["dependencies-extended"] -> dependencyRows extended
    _ -> fail "unknown test interpretation"

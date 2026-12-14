"""Run unchanged SMT-LIB queries with the pinned independent solver."""

from pathlib import Path
import sys


site = Path(sys.argv[1]).resolve(strict=True)
sys.path.insert(0, str(site))
import cvc5

if cvc5.__version__ != "1.3.3":
    raise RuntimeError("cvc5 version differs from the registered wheel")

solver = cvc5.Solver()
solver.setOption("incremental", "true")
solver.setOption("tlimit-per", "5000")
parser = cvc5.InputParser(solver)
path = Path(sys.argv[2])
parser.setStringInput(cvc5.InputLanguage.SMT_LIB_2_6, path.read_text(), path.name)
while True:
    command = parser.nextCommand()
    if command.isNull():
        break
    result = command.invoke(solver, parser.getSymbolManager()).strip()
    if result:
        print(result)

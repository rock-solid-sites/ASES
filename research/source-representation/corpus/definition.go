package main
import ("go/parser";"go/token";"go/ast";"fmt";"io";"os")
func main() {
 if len(os.Args)!=2 {os.Exit(1)}
 b,e:=io.ReadAll(io.LimitReader(os.Stdin,524289));if e!=nil || len(b)>524288 {os.Exit(1)}
 fs:=token.NewFileSet();f,e:=parser.ParseFile(fs,"source.go",b,parser.ParseComments);if e!=nil {os.Exit(1)}
 n:=0;var a,z token.Pos
 for _,d:=range f.Decls {
  switch x:=d.(type) {
  case *ast.FuncDecl:
   if x.Name.Name==os.Args[1] {n++;a=x.Pos();z=x.End();if x.Doc!=nil {a=x.Doc.Pos()}}
  case *ast.GenDecl:
   for _,s:=range x.Specs {if t,ok:=s.(*ast.TypeSpec);ok && t.Name.Name==os.Args[1] {n++;a=t.Pos();z=t.End();if len(x.Specs)==1 {a=x.Pos();z=x.End()};if t.Doc!=nil {a=t.Doc.Pos()} else if x.Doc!=nil && len(x.Specs)==1 {a=x.Doc.Pos()}}}
  }
 }
 if n!=1 {os.Exit(1)}
 fmt.Println(fs.Position(a).Line,fs.Position(z).Line)
}

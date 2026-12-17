package main
import ("encoding/json";"go/ast";"go/parser";"go/token";"io";"os";"path";"strconv")
type Ref struct {Name string `json:"name"`; Qualifier string `json:"qualifier"`; Package string `json:"package"`; Receiver string `json:"receiver"`; Line int `json:"line"`; Kind string `json:"kind"`}
type Decl struct {Name string `json:"name"`; Package string `json:"package"`; Receiver string `json:"receiver"`; Kind string `json:"kind"`; Start int `json:"start"`; End int `json:"end"`; Refs []Ref `json:"refs"`}
func typ(e ast.Expr)(string,string){switch x:=e.(type){case *ast.StarExpr:return typ(x.X);case *ast.Ident:return "",x.Name;case *ast.SelectorExpr:if q,ok:=x.X.(*ast.Ident);ok{return q.Name,x.Sel.Name}};return "",""}
func main(){
 raw,e:=io.ReadAll(io.LimitReader(os.Stdin,64*1024*1024+1));if e!=nil||len(raw)>64*1024*1024{os.Exit(1)}
 var files map[string]string;if json.Unmarshal(raw,&files)!=nil{os.Exit(1)}
 out:=map[string][]Decl{}
 for p,src:=range files{
  fs:=token.NewFileSet();f,e:=parser.ParseFile(fs,p,src,parser.ParseComments);if e!=nil{continue}
  imports:=map[string]string{};for _,im:=range f.Imports{v,e:=strconv.Unquote(im.Path.Value);if e!=nil{continue};n:=path.Base(v);if im.Name!=nil{n=im.Name.Name};imports[n]=v}
  for _,d:=range f.Decls{
   items:=[]Decl{};nodes:=[]ast.Node{};vars:=map[string][2]string{}
   switch x:=d.(type){
   case *ast.FuncDecl:
    rec:="";if x.Recv!=nil&&len(x.Recv.List)>0{_,rec=typ(x.Recv.List[0].Type)}
    for _,list:=range []*ast.FieldList{x.Recv,x.Type.Params}{if list!=nil{for _,field:=range list.List{q,t:=typ(field.Type);for _,n:=range field.Names{vars[n.Name]=[2]string{q,t}}}}}
    a:=x.Pos();if x.Doc!=nil{a=x.Doc.Pos()}
    items=append(items,Decl{Name:x.Name.Name,Package:f.Name.Name,Receiver:rec,Kind:"function",Start:fs.Position(a).Line,End:fs.Position(x.End()).Line});nodes=append(nodes,x)
   case *ast.GenDecl:
    for _,s:=range x.Specs{if t,ok:=s.(*ast.TypeSpec);ok{a,z:=t.Pos(),t.End();if len(x.Specs)==1{a,z=x.Pos(),x.End();if x.Doc!=nil{a=x.Doc.Pos()}};if t.Doc!=nil{a=t.Doc.Pos()};items=append(items,Decl{Name:t.Name.Name,Package:f.Name.Name,Kind:"type",Start:fs.Position(a).Line,End:fs.Position(z).Line});nodes=append(nodes,t)}}
   }
   for i,n:=range nodes{
    refs:=[]Ref{}
    ast.Inspect(n,func(v ast.Node)bool{
     var ex ast.Expr;kind:=""
     switch y:=v.(type){case *ast.CallExpr:ex=y.Fun;kind="call";case *ast.CompositeLit:ex=y.Type;kind="type_literal";case *ast.Field:ex=y.Type;kind="declared_type"}
     if ex==nil{return true}
     q,name:=typ(ex);if name==""{return true};pkg,recv:="",""
     if q!=""{if im,ok:=imports[q];ok{pkg=im}else if t,ok:=vars[q];ok{recv=t[1];if t[0]!=""{pkg=imports[t[0]]}}}
     refs=append(refs,Ref{Name:name,Qualifier:q,Package:pkg,Receiver:recv,Line:fs.Position(ex.Pos()).Line,Kind:kind});return true
    })
    items[i].Refs=refs;out[p]=append(out[p],items[i])
   }
  }
 }
 json.NewEncoder(os.Stdout).Encode(out)
}

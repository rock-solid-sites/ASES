package main
import (
 "encoding/json"
 "fmt"
 "os"
 "path/filepath"
 "sort"
 wapp "github.com/projectdiscovery/wappalyzergo"
)
type Observation struct {ID string `json:"id"`; Headers map[string][]string `json:"headers"`; Body string `json:"body"`}
type Input struct {Datasets map[string]map[string]interface{} `json:"datasets"`; Observations []Observation `json:"observations"`}
func main(){
 if len(os.Args)!=3 {panic("input output")}
 b,e:=os.ReadFile(os.Args[1]);if e!=nil{panic(e)}
 var in Input;if e=json.Unmarshal(b,&in);e!=nil{panic(e)}
 temp,e:=os.MkdirTemp("","fp02-datasets");if e!=nil{panic(e)};defer os.RemoveAll(temp)
 results:=map[string]map[string][]string{}
 for name,ds:=range in.Datasets {
  p:=filepath.Join(temp,name+".json");b,e:=json.Marshal(map[string]interface{}{"apps":map[string]interface{}{"Fixture":ds}});if e!=nil{panic(e)}
  if e=os.WriteFile(p,b,0600);e!=nil{panic(e)}
  engine,e:=wapp.NewFromFile(p,false,false);if e!=nil{panic(e)}
  results[name]=map[string][]string{}
  for _,o:=range in.Observations {
   v:=engine.Fingerprint(o.Headers,[]byte(o.Body));keys:=[]string{};for k:=range v{keys=append(keys,k)};sort.Strings(keys);results[name][o.ID]=keys
  }
 }
 b,e=json.Marshal(results);if e!=nil{panic(e)};if e=os.WriteFile(os.Args[2],b,0600);e!=nil{panic(e)}
 fmt.Println("Go native detector",len(in.Datasets),"datasets",len(in.Observations),"observations")
}

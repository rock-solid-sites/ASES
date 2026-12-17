package main
import ("encoding/json";"net/http";"net/http/httptest";"os";"regexp";"testing")
func TestPolicy(t *testing.T){
 var p struct{Fixtures map[string]json.RawMessage `json:"fixtures"`}
 raw,e:=os.ReadFile("protocol.json");if e!=nil{t.Fatal(e)};if e=json.Unmarshal(raw,&p);e!=nil{t.Fatal(e)}
 run:=func(a,b string) OutputFingerprint {
  srv:=httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter,r *http.Request){v:=p.Fixtures[r.URL.Path[1:]];w.Write([]byte("{\"Fixture\":"+string(v)+"}"))}));defer srv.Close()
  fs:=&Fingerprints{Apps:map[string]Fingerprint{}}
  for _,k:=range []string{a,b}{if e:=gatherFingerprintsFromURL(srv.URL+"/"+k,fs);e!=nil{t.Fatal(e)}}
  return normalizeFingerprints(fs).Apps["Fixture"]
 }
 a,b:=run("A","B"),run("B","A")
 if a.Description!="B"||b.Description!="A"||a.Headers["x-first"]!=""||b.Headers["x-second"]!=""||a.Headers["x-mode"]!="^b$"||b.Headers["x-mode"]!="^a$"{t.Fatal("replacement witness failed")}
 x:=run("escape","escape"); before:=regexp.MustCompile("(?i)^\\D+$");after:=regexp.MustCompile("(?i)"+x.Headers["x-mode"])
 if !before.MatchString("ABC")||after.MatchString("ABC")||before.MatchString("123")||!after.MatchString("123"){t.Fatal("regex witness failed")}
 report:=map[string]interface{}{"A_then_B":a,"B_then_A":b,"regex":map[string]interface{}{"before":"^\\D+$","after":x.Headers["x-mode"],"ABC_before":before.MatchString("ABC"),"ABC_after":after.MatchString("ABC"),"123_before":before.MatchString("123"),"123_after":after.MatchString("123")}}
 out,_:=json.Marshal(report);if e=os.WriteFile("go-result.json",out,0600);e!=nil{t.Fatal(e)}
}

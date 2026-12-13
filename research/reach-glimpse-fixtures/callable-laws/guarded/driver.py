"""Extend the earlier bounded interpreter without replacing its coarse results."""
import pathlib,sys
src=pathlib.Path(sys.argv[1]).read_text()
src=src[:src.index('defs=Flow.load(')]
old='''    {_,env,events}=eval(cond,env,defs,depth,events)
    {values,events}=Enum.reduce(clauses,{[],events},fn'''
new='''    {condition,env,events}=eval(cond,env,defs,depth,events)
    clauses=case condition do
      [{:bool,b}]->Enum.filter(clauses,fn
        {:clause,_,[{:atom,_,c}],[],_}-> b==c
        _-> true
      end)
      _->clauses
    end
    {values,events}=Enum.reduce(clauses,{[],events},fn'''
assert src.count(old)==1;src=src.replace(old,new)
anchor='  def eval({k,_,_},env,_,_,events) when k in [:integer,:atom,:float,:string]'
assert src.count(anchor)==1
src=src.replace(anchor,'  def eval({:atom,_,b},env,_,_,events) when b in [true,false],do: {[{:bool,b}],env,events}\n'+anchor)
src+='''
defs=Flow.load(System.fetch_env!("EMITTED"))
roots=[{:correlated,2,1},{:independent,3,2},{:conditional,2,1}]
rows=Map.new(roots,fn {f,a,boolean_count}->
  guards=Enum.reduce(1..boolean_count,[[]],fn _,acc -> for p<-acc,b<-[true,false],do: p++[b] end)
  run=fn args ->
    {_,events}=Flow.invoke({:named,f,a},args,defs,0,[])
    true=Enum.all?(events,&(&1.kind in ["dynamic_call","named_call"]))
    Enum.reverse(events)|>Enum.filter(&(&1.kind=="dynamic_call"))
  end
  coarse=run.(List.duplicate([:unknown],a))
  paths=for g<-guards do
    events=run.(Enum.map(g,fn b->[{:bool,b}] end)++[[:unknown]])
    %{guard: g,events: events}
  end
  {Atom.to_string(f),%{coarse: coarse,paths: paths}}
end)
File.write!(Path.join(System.fetch_env!("RESULTS"),"guarded.json"),:json.encode(rows))
'''
pathlib.Path(sys.argv[2]).write_text(src)

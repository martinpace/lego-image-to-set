"""Use visual residuals to propose edits and accept only consistent improvements."""
from statistics import mean
from scene import require


def shift(metric,target,axis,pitch,low,high):
    rect=metric["box"]
    require(rect is not None and pitch>0,"missing landmark or scale")
    delta=(target[axis]+target[axis+2]-rect[axis]-rect[axis+2])/2
    return max(low,min(high,round(delta/pitch)))


def proposals(state,view,cfg):
    marks=view["landmarks"]
    def move(key,axis,pitch,lo,hi):
        return shift(marks[key],cfg["targets"][key],axis,pitch,lo,hi)
    # 40-stud wall. Screen pitch approximates perspective at the front modules.
    pitch=(cfg["wall"][1]-cfg["wall"][0])/40
    if not state["lamp"]:
        yield "yard",dict(state,casks=move("barrels",0,pitch*1.2,0,6),
                          horse=move("horse",0,pitch*1.2,-2,0),
                          lamp=move("lamp",1,pitch,-2,0)<0)
    if state["drop"]<6 and move("skull",1,pitch*1.2,0,2):
        yield "entry",dict(state,drop=min(6,state["drop"]+3*move("skull",1,pitch*1.2,1,2)),
                           recess=True,light=view["colors"]["post"]["error"]>.15)
    if state["windows"]<2:
        up=-move("single",1,pitch*.4,-2,0)
        if up:
            yield "glazing",dict(state,windows=min(2,state["windows"]+up))
    if state["drop"]==6:
        yield "higher",dict(state,drop=3)


def improvement(before,after):
    require(before and set(before)==set(after),"different camera sets")
    return min(before[k]["loss"]-after[k]["loss"] for k in before)


def search(start,evaluate,suggest,epsilon=.0001,rounds=5):
    require(epsilon>=0 and rounds>0,"search limits")
    state=start
    best=evaluate("baseline",start)
    history=[]
    seen=[start]
    for step in range(1,rounds+1):
        options=[]
        for label,candidate in suggest(state,best):
            if candidate in seen:
                continue
            seen.append(candidate)
            key=f"r{step}-{label}"
            trial=dict(id=key,parent=best["id"],state=candidate)
            history.append(trial)
            try:
                result=evaluate(key,candidate)
            except ValueError as e:
                trial["status"]="invalid"
                trial["reason"]=str(e)
                continue
            delta=improvement(best["views"],result["views"])
            trial.update(min_gain=delta,status="no consistent gain")
            if delta>epsilon:
                trial["status"]="alternative"
                options.append((mean(v["loss"] for v in result["views"].values()),key,result,trial))
        if not options:
            break
        _,_,best,winning=min(options)
        winning["status"]="accepted"
        state=winning["state"]
    return best,history

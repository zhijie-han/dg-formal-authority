"""No score before two independent sets are complete. No fuzzy auto-merges."""
import csv,sys,unicodedata,re
from pathlib import Path
def read(p):
 with p.open(encoding='utf-8-sig',newline='')as f:return list(csv.DictReader(f))
def unique(p):
 data=read(p);d={r['记录ID']:r for r in data}
 if not d or ''in d or len(d)!=len(data):raise ValueError('记录ID为空、重复或尚未独立全编')
 return d
def norm(s):return re.sub(r'\s+','',unicodedata.normalize('NFKC',s))
def val(r,k):
 v=r[k].strip()
 return tuple(sorted(set(norm(x)for x in v.split('｜')))) if k in ['对象','授权明确度','持有者类别']else norm(v)
def run(a,b,sample,done,pairs,dst):
 A=unique(a);B=unique(b);versions={v['版本ID']:v['文本SHA256']for v in read(sample)}
 stat=read(done)
 if len(stat)!=9 or {r['版本ID']:r['文本SHA256']for r in stat}!=versions or any(r['独立全编已完成']!='是' or r['信号逐条人工已核']!='是' or not r['编码者代号'] or not r['日期']for r in stat):raise ValueError('九版独立完成或人工核查登记不齐')
 core='版本ID 条款或段落 具体机关或原文角色 事项 动作 道义 权利 对象 程序角色 授权明确度 指令信号 持有者层级 作用对象层级'.split()
 comp='道义 权利 对象 程序角色 授权明确度 指令信号 持有者层级 作用对象层级 持有者类别 议事牵头机关 牵头负责人党政属性 条件 处置或后续程序 边界 方向动作'.split()
 for d in [A,B]:
  if set(r['版本ID']for r in d.values())!=set(versions):raise ValueError('版本集合不一致')
  for r in d.values():
   if any(not r[k].strip()for k in core):raise ValueError('核心字段缺失 '+r['记录ID'])
 aseen=set();bseen=set();detail=[];yes=0
 for p in read(pairs):
  x=p['初编ID'].strip();y=p['复核ID'].strip()
  if not x and not y or x and(x in aseen or x not in A)or y and(y in bseen or y not in B):raise ValueError('非法或重复配对')
  if x:aseen.add(x)
  if y:bseen.add(y)
  if x and y:
   if A[x]['版本ID']!=B[y]['版本ID'] or p['条文主体事项动作对齐确认']!='是' or p['合法空值已核']!='是':raise ValueError('跨版或未经双方确认的对齐及空值')
   dif=[k for k in comp if val(A[x],k)!=val(B[y],k)]
   label='｜'.join(dif)if dif else '完全一致';yes+=not dif
  else:label='仅初编' if x else '仅复核'
  detail.append([x,y,label,p['对齐说明'],'','',''])
 if aseen!=set(A)or bseen!=set(B):raise ValueError('配对并集不完整，须包含单边行')
 with dst.open('x',encoding='utf-8-sig',newline='')as f:
  w=csv.writer(f);w.writerow('初编ID 复核ID 初始分歧 对齐说明 研究者裁定 理由 日期'.split());w.writerows(detail)
 print(yes,len(detail),yes/len(detail))
if __name__=='__main__':run(*map(Path,sys.argv[1:]))

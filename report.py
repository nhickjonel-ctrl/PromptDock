import json,csv,statistics,math,html
from pathlib import Path
root=Path('results')
def read(s):
    p=root/(s+'.jsonl')
    return list(map(json.loads,p.open())) if p.exists() else []
def metrics(rows):
    ts=sorted(r['ms'] for r in rows if r['ms'] is not None)
    passed=sum(r['passed'] for r in rows)
    m=dict(executed=len(rows),passed=passed,failed=len(rows)-passed,accuracy=round(100*passed/len(rows),2) if rows else None)
    if ts:m.update(mean_ms=round(statistics.mean(ts),2),median_ms=round(statistics.median(ts),2),p95_ms=round(ts[math.ceil(.95*len(ts))-1],2))
    return m
def groups(rows,field):
    return {k:metrics([r for r in rows if r[field]==k]) for k in dict.fromkeys(r[field] for r in rows)}
suites={k:read(k) for k in ['cases','model','regression','stress_final','desktop','extra','recheck','recovery']}
rows=[dict(suite=k,**r) for k,values in suites.items() for r in values]
hardware=list(csv.reader((root/'metrics.csv').open()))
def column(n):
    return [float(r[n]) for r in hardware if len(r)>n and r[n]]
def avg(n):return round(statistics.mean(column(n)),2)
system=dict(samples=len(hardware),sample_span_s=round(max(column(0))-min(column(0)),1),benchmark_peak_rss_MiB=round(max(column(1))/1048576,1),minimum_free_RAM_MiB=round(min(column(4))/1048576,1),mean_system_cpu_percent=avg(2),peak_system_cpu_percent=max(column(2)),mean_gpu_percent=avg(6),peak_gpu_percent=max(column(6)),peak_system_VRAM_MiB=max(column(5)),gpu_peak_C=max(column(7)))
skipped=['Physical network adapter shutdown','Real Explorer restart','Computer sleep and resume','Forced total VRAM exhaustion','Forced full CPU saturation','CPU temperature measurement','10,000 desktop clicks or 10,000 LLM generations']
notes=[
'The primary endurance run uses sequential backend requests in Output Only mode. It does not measure general AI accuracy. Difficulty labels describe the submitted programs. The extreme tier combines a recursive memoized generator transformation with a second algorithm.',
'Cases use deterministic template families with randomized compositions, ordering, predicates and inputs (seed 483015). Python 3.14 on the host computes expected stdout from trusted templates only. CPython 3.15.2 in WASI computes actual stdout. Security probes use explicit expected strings. Shared Python semantics mean the oracle is not an independent proof of algorithm correctness.',
'The initial AI suite used 40 HumanEval tasks sampled without replacement (seed 9101), 10 multiple-choice questions and 10 debugging problems. Public benchmark exposure in training is unknown. Hidden checks were withheld from prompts. The regression suite repeats the same tasks after changes. Rechecks are targeted retries. Do not combine these scores into one accuracy claim.',
'Failures and repairs are retained in failures.json and the JSONL files. Reports count each scored suite separately. Historical diagnostic runs and manual spot checks are not added to totals. Desktop checks have no per-case latency. Percentiles are nearest rank.',
'Offline operation uses local files and a loopback server. An audit hook blocks external Python socket connections. Guest WASI does not inherit network or user files. The host stayed online. This is not a machine-wide air-gap test.',
'Resource samples every few seconds during the primary run include other applications and overlapping AI tests. RAM peak is the primary benchmark process only. GPU memory and utilization are device totals. Low memory occurred naturally. Timings include local initialization and assume this laptop and workload.',
'Python output and generated code have different reliability. Syntax, visible examples and runtime checks do not prove correctness. Host I/O, network, subprocesses, native packages and actual OS threads are unavailable inside the guest. Some related tasks can only receive generated code or an explanation.',
'The main run started on the first offline build. Subsequent changes to routing, model prompts and resource management were evaluated separately. The entire 10,000-case run was not repeated on the final executable.']
notes.extend([
'Model failures included edge conditions, tuple notation, conflicting function names, per-row versus global arithmetic, and changed behavior at exact boundaries. Verification now extracts examples from doctests, arrows and labeled inputs, checks the requested signature and reports observed versus expected values to the repair pass.',
'The full model rerun passed 34/40 HumanEval, 10/10 debugging and 10/10 MCQ. Two failures from that rerun passed after further changes. Four remained unresolved on the targeted repeat (HumanEval 163, 127, 65, 115). Three were rejected by the verifier. Task 115 produced syntactically valid code with incorrect hidden behavior.',
'A diagnostic desktop check initially queried the wrong window class and a clipboard read raced a lock. The harness now checks the shell class and retries busy reads. A Calculate expression could be parsed as a Python call. Explicit command detection was moved ahead of expression execution. Builtin fill-in questions now use operation matching. Earlier failures remain in the initial and intermediate JSONL logs.',
'Before installation, free disk space was about 119 GB after model retrieval. GPU cold loading took about 15 seconds in a standalone trial. Releasing staged memory pages after offload reduced resident host memory of the model process during testing. Configured execution limits are visible in the README.',
'Anonymous template families test many inputs and arrangements, not 10,000 independent natural-language questions. The suite includes in-memory multi-module code, coroutines, denied threading and process operations. It does not validate genuine parallel workloads or complete on-disk projects.'
])
report={'hardware':'Windows 11 Home 10.0.26300 | Core i5-12450H | 16 GB RAM | RTX 4050 Laptop 6141 MiB | Vulkan | Qwen2.5-Coder 7B Q4_K_M and 1.5B fallback','primary':metrics(suites['cases']),'primary_skipped':10000-len(suites['cases']),'primary_by_difficulty':groups(suites['cases'],'difficulty'),'primary_by_topic':groups(suites['cases'],'topic'),'suites':groups(rows,'suite'),'model_first':groups(suites['model'],'topic'),'model_regression':groups(suites['regression'],'topic'),'supplemental':groups(suites['extra'],'topic'),'resources':system,'not_run':skipped,'method':notes}
(root/'report.json').write_text(json.dumps(report,indent=2))
(root/'failures.json').write_text(json.dumps([r for r in rows if not r['passed']],indent=2))
with (root/'results.csv').open('w',newline='',encoding='utf-8-sig') as f:
    writer=csv.DictWriter(f,fieldnames=['suite','id','difficulty','topic','passed','ms'],extrasaction='ignore')
    writer.writeheader();writer.writerows(rows)
def table(title,d):
    if not d:return ''
    fields=['executed','passed','failed','accuracy','mean_ms','median_ms','p95_ms']
    h='<h2>'+title+'</h2><table><thead><tr><th>Group</th>'+''.join('<th>'+k.replace('_',' ')+'</th>' for k in fields)+'</tr></thead><tbody>'
    for name,row in d.items():
        h+='<tr><td>'+html.escape(name)+'</td>'+''.join('<td>'+str(row.get(k,'–'))+('%' if k=='accuracy' else '')+'</td>' for k in fields)+'</tr>'
    return h+'</tbody></table>'
h='''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>PromptDock | Offline evaluation</title>
<style>body{font:16px/1.6 Segoe UI,system-ui;color:#142f40;margin:4% auto;max-width:1100px;padding:0 4%;background:#f7fafc}h1{font-size:36px;margin:6px 0}h2{margin-top:34px}table{font-variant-numeric:tabular-nums;border-collapse:collapse;background:white;width:100%;font-size:14px;display:block;overflow:auto}th,td{padding:8px 14px;border-bottom:1px solid #dce6ec;text-align:right;white-space:nowrap}td:first-child,th:first-child{text-align:left;width:100%}th{background:#12364a;color:white}small{color:#137564;font-weight:bold;letter-spacing:2px}p{max-width:90ch}a{color:#075b84}summary{cursor:pointer}</style><small>PROMPTDOCK / LOCAL PYTHON</small><h1>Offline evaluation</h1>'''
h+='<p>'+report['hardware']+'</p><p><b>Primary run</b> · '+str(len(suites['cases']))+' submitted programs · '+str(report['primary_skipped'])+' skipped. These results measure interpreter output, not overall AI accuracy.</p>'
for key,title in [('primary_by_difficulty','Interpreter by difficulty'),('model_first','Model evaluation · first run'),('model_regression','Model evaluation · repeated tasks'),('suites','Scored runs'),('supplemental','Additional checks')]:h+=table(title,report[key])
h+='<h2>Resource samples</h2><ul>'+''.join('<li>'+k.replace('_',' ')+' · '+str(v)+'</li>' for k,v in system.items())+'</ul>'
h+='<h2>Coverage and limitations</h2><p>Not tested · '+', '.join(skipped)+'</p>'+''.join('<p>'+html.escape(n)+'</p>' for n in notes)
h+=table('Interpreter by topic',report['primary_by_topic'])
h+='<h2>Individual checks</h2>'+''.join('<details><summary>'+k+'</summary>'+table(k,{r['id']:metrics([r]) for r in suites[k]})+'</details>' for k in ['desktop','stress_final','recovery','recheck'])
h+='<p><a href="results.csv">Case data</a> · <a href="report.json">Summary JSON</a> · <a href="failures.json">Failure records</a></p></html>'
(root/'report.html').write_text(h,encoding='utf8')
print(report['suites'],system)

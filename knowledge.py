import sqlite3,re,html,sys,importlib.metadata,os
from pathlib import Path
base=Path(os.environ['LOCALAPPDATA'])/'PromptDock'
base.mkdir(exist_ok=True)
db=sqlite3.connect(base/'knowledge.sqlite')
db.execute('DROP TABLE IF EXISTS docs')
db.execute('CREATE VIRTUAL TABLE docs USING fts5(title,body)')
def add(title,s):
    text=' '.join(s.split())
    for i in range(0,len(text),1400):
        row=text[max(0,i-80):i+1400]
        if len(row)>30:db.execute('INSERT INTO docs VALUES (?,?)',(title,row))
root=Path(sys.base_prefix)/'Doc/html'
for group in ['library','reference','tutorial','faq','howto']:
    for f in (root/group).glob('*.html'):
        s=f.read_text(encoding='utf8',errors='replace')
        s=re.sub(r'(?is)<(script|style|nav).*?</\1>',' ',s)
        add(group+'/'+f.stem,html.unescape(re.sub('<[^>]*>',' ',s)))
for dist in importlib.metadata.distributions():
    add('installed/'+str(dist.name),dist.metadata.get_payload() or dist.metadata.get('Summary',''))
for row in [
('Dijkstra weighted shortest path','For nonnegative edge costs use a min heap of tentative distances, ignore stale entries, relax each outgoing edge. O((V+E) log V) time with a binary heap. Negative weights require Bellman-Ford or another suitable method.'),
('graph traversal and BFS','Use deque.popleft and a visited set for breadth-first search in O(V+E) time. For all pairs shortest paths Floyd-Warshall updates d[i][j]=min(d[i][j],d[i][k]+d[k][j]) with k outermost.'),
('dynamic programming knapsack','For 0/1 knapsack update capacities in descending order: dp[c]=max(dp[c],dp[c-w]+v). Ascending order permits reuse.'),
('math formulas','Sum 1 through n is n*(n+1)//2. Sum of squares is n*(n+1)*(2*n+1)//6. For integer combinations use math.comb(n,k).'),
('IndentationError debugging','Follow a colon after def, if, else, for or while with an indented suite. Use four spaces per level. Align else with the corresponding if.'),
('time complexity','Binary search halves the search interval each iteration and costs O(log n). A list scan costs O(n). Sorting with sorted has worst case O(n log n). Nested full loops multiply their traversal counts.')]:add(*row)
db.commit()
print(db.execute('select count(*),count(distinct title) from docs').fetchone())

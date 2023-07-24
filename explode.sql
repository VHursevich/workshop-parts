WITH RECURSIVE tree(part, qty, chain, cycle) AS (
 SELECT root, units, '/'||root||'/', 0 FROM job
 UNION ALL
 SELECT e.child, t.qty*e.units, t.chain||e.child||'/',
        instr(t.chain,'/'||e.child||'/')>0
 FROM tree t JOIN edges e ON t.part=e.parent WHERE NOT t.cycle
)
SELECT name, sum(qty)
FROM tree JOIN parts ON id=part
WHERE NOT EXISTS(SELECT 1 FROM edges WHERE parent=part)
  AND NOT EXISTS(SELECT 1 FROM tree WHERE cycle)
GROUP BY id,name
UNION ALL SELECT 'CYCLE',0 WHERE EXISTS(SELECT 1 FROM tree WHERE cycle)
ORDER BY 1;

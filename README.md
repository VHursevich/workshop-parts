# Parts for a folding stool

The order is two stools and a spare brace. One brace is already assembled. The seats and remaining braces need sixteen screws between them. There are three screws in the drawer. They come in packs of twelve.

~~~sh
python3 -m workshop examples/batch.json
python3 -m workshop examples/batch.json --budget 5000
~~~

Buy two packs and keep eleven screws. Total materials cost 2,100 cents. The longest chain takes seven days, including four to wait for a board. With a 5,000-cent budget the workshop can make two complete bundles for 4,785 cents. A third would bring the bill to 7,650.

## Change the job

Edit [the batch](examples/batch.json). A build maps part IDs to positive quantities. For each part supply a name, optional stock, optional lead time in whole days, and one of the following.

* A manufactured part has a nonempty components map. Its lead time covers the whole batch after the last input is ready.
* A purchased part has an integer price in cents per pack and a pack size defaulting to one.

The planner processes all parents before their children. Stock is consumed once from combined demand. A spare already on the shelf brings no new demand for its children. The reverse pass schedules independent operations in parallel. Shared components become available as one batch. Labor cost, workstation limits and partial deliveries are outside this model.

Add --json to see direct and inherited demand per parent, stock consumed, lead times and leftover quantities. The budget mode searches whole multiples of the original order by binary search. The default ceiling is 10,000 bundles. An at_limit result means the true maximum may be higher.

The original recursive [SQLite query](explode.sql) expands a single order along every path and reports a cycle instead of a partial result. Run `python3 check.py` for that example. The Python planner rejects cycles even in unused assemblies. Its zero-stock unit-pack totals are compared against the SQL query on 50 generated acyclic graphs in `python3 -m unittest`. Python 3.10+ suffices.

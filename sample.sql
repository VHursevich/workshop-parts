CREATE TABLE job(root INTEGER, units INTEGER);
CREATE TABLE parts(id INTEGER PRIMARY KEY,name TEXT);
CREATE TABLE edges(parent INT,child INT,units INT CHECK(units>0));
INSERT INTO job VALUES(1,2);
INSERT INTO parts VALUES (1,'stool'),(2,'seat'),(3,'brace'),(4,'screw'),(5,'board'),(6,'leg');
INSERT INTO edges VALUES(1,2,1),(1,3,2),(2,5,1),(2,4,4),(3,4,2),(3,6,2);

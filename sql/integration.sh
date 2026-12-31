#!/bin/bash
set -eu
d=$(mktemp -d)
export PATH=/usr/lib/postgresql/14/bin:$PATH
trap 'pg_ctl -D "$d/pg" stop >/dev/null || true' EXIT
initdb -D "$d/pg" -A trust >/dev/null
pg_ctl -D "$d/pg" -o "-k $d -h ''" -l "$d/log" start
load(){
cat sql/schema.sql
for table in users devices channels sessions events conversions; do
file="$PWD/data/$table.csv"
tr -d "\r" < "$file" > "$d/$table.csv"; file="$d/$table.csv"
cols=$(head -1 "$file" | tr -d '\r')
if [ "$1" = pg ]; then
echo "\copy $table($cols) FROM '$file' CSV HEADER"
else
echo "LOAD DATA LOCAL INFILE '$file' INTO TABLE $table FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '\"' LINES TERMINATED BY '\\n' IGNORE 1 LINES ($cols);"
fi
done
echo "SELECT COUNT(*),COUNT(DISTINCT uid),SUM(amount) FROM demo UNION ALL SELECT COUNT(*),COUNT(DISTINCT uid),SUM(amount) FROM orders_real ORDER BY 1;"
}
check(){
printf '%s\n' "$1"
[ "$1" = "$(printf '3416\t872\t1599081.24\n11447\t4000\t112667.00')" ]
}
check "$(load pg | psql -XqAt -F $'\t' -v ON_ERROR_STOP=1 -h "$d" postgres)"
base=$HOME/analytics-lab
export LD_LIBRARY_PATH=$base/usr/lib/x86_64-linux-gnu:$base/lib/x86_64-linux-gnu
server="$base/usr/sbin/mysqld"
opts=(--no-defaults --basedir="$base/usr" --datadir="$d/db" --skip-networking --mysqlx=OFF --socket="$d/mysql.sock" --innodb-flush-log-at-trx-commit=2 --secure-file-priv=NULL --log-error="$d/mysql.log")
"$server" "${opts[@]}" --initialize-insecure
"$server" "${opts[@]}" --daemonize --local-infile=1
client=("$base/usr/bin/mysql" --no-defaults -S "$d/mysql.sock" -uroot -BN --local-infile=1)
trap '"${client[@]}" -e SHUTDOWN; pg_ctl -D "$d/pg" stop' EXIT
"${client[@]}" -e "CREATE DATABASE lab"
check "$(load mysql | "${client[@]}" lab)"
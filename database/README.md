For local dev

install a local container to run db2
podman run -h db2server --name db2server --platform linux/amd64 --privileged=true -p 50000:50000 --env-file .env_list -v db2_data:/database -d icr.io/db2_community/db2

.env_list file
BASH
```
LICENSE=accept
DB2INSTANCE=db2inst1
DB2INST1_PASSWORD=Iv3S1WillB3OfS!
DB2_ACCEPT_EULA=Y
DB2DBDFT=testd
DBNAME=testdb
BLU=false
ENABLE_ORACLE_COMPATIBILITY=false
UPDATEAVAIL=NO
TO_CREATE_SAMPLEDB=false
REPODB=false
IS_OSXFS=true
PERSISTENT_HOME=false
HADR_ENABLED=false
PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin:/home/db2inst1/sqllib/bin:/home/db2inst1/sqllib/adm
ETCD_ENDPOINT=
ETCD_USERNAME=
ETCD_PASSWORD=
```

# Start db2
bash
```
podman exec -it --user db2inst1 db2server db2start
```

# Copy schema and data

bash
```
podman cp init_db2.sql db2server:/home/db2inst1
podman cp database/sample_data_db2.sql db2server:/home/db2inst1/
```

# Log into db2 server
bash
``` 
podman exec -it --user db2inst1 db2server bash
```

bash
```
cd /home/db2inst1
db2 -tvf init_db2.sql
db2 -tvf sample_data_db2.sql
```
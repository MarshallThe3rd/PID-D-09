use master;
create table blocks (zone_id varchar(10) primary key, crop varchar(30), area_m2 double, kc double,
  moisture_min double, moisture_max double, deficit_threshold_mm double);
insert into blocks values
 ('BLOK-1','jagung',500,1.0,15,45,10),('BLOK-2','jagung',500,1.0,15,45,10),
 ('BLOK-3','cabai',500,0.9,20,45,8),('BLOK-4','cabai',500,0.9,20,45,8),
 ('BLOK-5','kedelai',500,0.8,18,45,9),('BLOK-6','kedelai',500,0.8,18,45,9);
create table devices (device_id varchar(20) primary key, device_type varchar(10), zone_id varchar(10));
insert into devices values
 ('SOIL-01-10','soil','BLOK-1'),('SOIL-01-30','soil','BLOK-1'),('SOIL-02-10','soil','BLOK-2'),('SOIL-02-30','soil','BLOK-2'),
 ('SOIL-03-10','soil','BLOK-3'),('SOIL-03-30','soil','BLOK-3'),('SOIL-04-10','soil','BLOK-4'),('SOIL-04-30','soil','BLOK-4'),
 ('SOIL-05-10','soil','BLOK-5'),('SOIL-05-30','soil','BLOK-5'),('SOIL-06-10','soil','BLOK-6'),('SOIL-06-30','soil','BLOK-6'),
 ('WEATHER-1','weather','LAHAN'),('WEATHER-2','weather','LAHAN'),
 ('VALVE-01','valve','BLOK-1'),('VALVE-02','valve','BLOK-2'),('VALVE-03','valve','BLOK-3'),
 ('VALVE-04','valve','BLOK-4'),('VALVE-05','valve','BLOK-5'),('VALVE-06','valve','BLOK-6');
insert into devices values ('SOIL-01-60','soil','BLOK-1'),('SOIL-02-60','soil','BLOK-2'),('SOIL-03-60','soil','BLOK-3'),('SOIL-04-60','soil','BLOK-4'),('SOIL-05-60','soil','BLOK-5'),('SOIL-06-60','soil','BLOK-6');

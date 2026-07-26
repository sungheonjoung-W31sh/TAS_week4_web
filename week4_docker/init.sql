CREATE TABLE users (
    num INT AUTO_INCREMENT PRIMARY KEY,
    id VARCHAR(50) NOT NULL UNIQUE,
    password VARCHAR(50) NOT NULL,
	Affiliation VARCHAR(50),
	name VARCHAR(20) NOT NULL,
	EMAIL VARCHAR(50),
	Gender VARCHAR(10),
	profile VARCHAR(60) DEFAULT 'default.png'
);


INSERT INTO users (id, password, Affiliation, name, EMAIL, Gender) VALUES ('test', '1111', 'TAS', 'Tas Kim', 'test@tas.com', null );
INSERT INTO users (id, password, Affiliation, name, EMAIL, Gender, profile) VALUES ('admin', '1414', 'ADMIN', 'Admin Park', 'adminpark@admin.com', 'male' , 'admin.png');
INSERT INTO users (id, password, Affiliation, name, EMAIL, Gender, profile) VALUES ('boy1', '1111', 'TeamH4C', 'Sung-Heon Joung', 'sungheon.joung@tas.com', 'male' , 'boy1.png');
INSERT INTO users (id, password, Affiliation, name, EMAIL, Gender, profile) VALUES ('girl2', '2222', 'Yeonsei', 'Novi Meslan', 'NoviMeslan@yeonsei.edu', 'female' , 'girl2.jpg');
INSERT INTO users (id, password, Affiliation, name, EMAIL, Gender) VALUES ('user3', '3333', null, 'John Doe', null, null );


CREATE TABLE posts (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(30) NOT NULL,
    content VARCHAR(100),
    writer VARCHAR(20) NOT NULL,
	secret_post BOOLEAN DEFAULT 0,
	post_passwd VARCHAR(50) DEFAULT NULL,
	attachment VARCHAR(100)
);

INSERT INTO posts (title, content, writer) VALUES ('admin upload test', 'upload testing upload testing', 'admin');
INSERT INTO posts (title, content, writer, attachment) VALUES ('Hello', 'Hello? is it working?', 'test', 'test.txt');
INSERT INTO posts (title, content, writer) VALUES ('boy1 testing', 'test complete test complete', 'boy1');
INSERT INTO posts (title, content, writer) VALUES ('girl2 alphabet', 'abcdefghijk', 'girl2');
INSERT INTO posts (title, content, writer, attachment) VALUES ('user3 friends', 'user1 | user 2 | test', 'user3', 'address.txt');
INSERT INTO posts (title, content, writer, secret_post, post_passwd, attachment) VALUES ('secret post', 'secret post testing', 'admin', 1, '1212', 'account_info.txt');
-- MySQL dump 10.13  Distrib 8.0.46, for Win64 (x86_64)
--
-- Host: localhost    Database: smartq_db
-- ------------------------------------------------------
-- Server version	8.0.46

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!50503 SET NAMES utf8mb4 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;

--
-- Table structure for table `auth_group`
--

DROP TABLE IF EXISTS `auth_group`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `auth_group` (
  `id` int NOT NULL AUTO_INCREMENT,
  `name` varchar(150) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `name` (`name`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `auth_group`
--

LOCK TABLES `auth_group` WRITE;
/*!40000 ALTER TABLE `auth_group` DISABLE KEYS */;
/*!40000 ALTER TABLE `auth_group` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `auth_group_permissions`
--

DROP TABLE IF EXISTS `auth_group_permissions`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `auth_group_permissions` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `group_id` int NOT NULL,
  `permission_id` int NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `auth_group_permissions_group_id_permission_id_0cd325b0_uniq` (`group_id`,`permission_id`),
  KEY `auth_group_permissio_permission_id_84c5c92e_fk_auth_perm` (`permission_id`),
  CONSTRAINT `auth_group_permissio_permission_id_84c5c92e_fk_auth_perm` FOREIGN KEY (`permission_id`) REFERENCES `auth_permission` (`id`),
  CONSTRAINT `auth_group_permissions_group_id_b120cbf9_fk_auth_group_id` FOREIGN KEY (`group_id`) REFERENCES `auth_group` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `auth_group_permissions`
--

LOCK TABLES `auth_group_permissions` WRITE;
/*!40000 ALTER TABLE `auth_group_permissions` DISABLE KEYS */;
/*!40000 ALTER TABLE `auth_group_permissions` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `auth_permission`
--

DROP TABLE IF EXISTS `auth_permission`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `auth_permission` (
  `id` int NOT NULL AUTO_INCREMENT,
  `name` varchar(255) NOT NULL,
  `content_type_id` int NOT NULL,
  `codename` varchar(100) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `auth_permission_content_type_id_codename_01ab375a_uniq` (`content_type_id`,`codename`),
  CONSTRAINT `auth_permission_content_type_id_2f476e4b_fk_django_co` FOREIGN KEY (`content_type_id`) REFERENCES `django_content_type` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=33 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `auth_permission`
--

LOCK TABLES `auth_permission` WRITE;
/*!40000 ALTER TABLE `auth_permission` DISABLE KEYS */;
INSERT INTO `auth_permission` VALUES (1,'Can add log entry',1,'add_logentry'),(2,'Can change log entry',1,'change_logentry'),(3,'Can delete log entry',1,'delete_logentry'),(4,'Can view log entry',1,'view_logentry'),(5,'Can add permission',2,'add_permission'),(6,'Can change permission',2,'change_permission'),(7,'Can delete permission',2,'delete_permission'),(8,'Can view permission',2,'view_permission'),(9,'Can add group',3,'add_group'),(10,'Can change group',3,'change_group'),(11,'Can delete group',3,'delete_group'),(12,'Can view group',3,'view_group'),(13,'Can add user',4,'add_user'),(14,'Can change user',4,'change_user'),(15,'Can delete user',4,'delete_user'),(16,'Can view user',4,'view_user'),(17,'Can add content type',5,'add_contenttype'),(18,'Can change content type',5,'change_contenttype'),(19,'Can delete content type',5,'delete_contenttype'),(20,'Can view content type',5,'view_contenttype'),(21,'Can add session',6,'add_session'),(22,'Can change session',6,'change_session'),(23,'Can delete session',6,'delete_session'),(24,'Can view session',6,'view_session'),(25,'Can add queue token',7,'add_queuetoken'),(26,'Can change queue token',7,'change_queuetoken'),(27,'Can delete queue token',7,'delete_queuetoken'),(28,'Can view queue token',7,'view_queuetoken'),(29,'Can add daily token counter',8,'add_dailytokencounter'),(30,'Can change daily token counter',8,'change_dailytokencounter'),(31,'Can delete daily token counter',8,'delete_dailytokencounter'),(32,'Can view daily token counter',8,'view_dailytokencounter');
/*!40000 ALTER TABLE `auth_permission` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `auth_user`
--

DROP TABLE IF EXISTS `auth_user`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `auth_user` (
  `id` int NOT NULL AUTO_INCREMENT,
  `password` varchar(128) NOT NULL,
  `last_login` datetime(6) DEFAULT NULL,
  `is_superuser` tinyint(1) NOT NULL,
  `username` varchar(150) NOT NULL,
  `first_name` varchar(150) NOT NULL,
  `last_name` varchar(150) NOT NULL,
  `email` varchar(254) NOT NULL,
  `is_staff` tinyint(1) NOT NULL,
  `is_active` tinyint(1) NOT NULL,
  `date_joined` datetime(6) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `username` (`username`)
) ENGINE=InnoDB AUTO_INCREMENT=13 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `auth_user`
--

LOCK TABLES `auth_user` WRITE;
/*!40000 ALTER TABLE `auth_user` DISABLE KEYS */;
INSERT INTO `auth_user` VALUES (1,'pbkdf2_sha256$1000000$eRd7rPWzBcivPIwRD9hjGL$mPalFyvjFH6dBKOR1PN+ozUevJuOKKy+L9414Rxviz8=','2026-12-07 16:21:49.173763',0,'shraddhakumbhar552@','Shraddha','','kumbharshraddha217@gmail.com',0,1,'2026-12-07 16:21:47.247934'),(2,'',NULL,0,'smartq_sample_1','Aarav Patil','','',0,1,'2026-12-08 03:24:25.062386'),(3,'',NULL,0,'smartq_sample_2','Isha Sharma','','',0,1,'2026-12-08 03:24:25.093413'),(4,'',NULL,0,'smartq_sample_3','Rohan Jadhav','','',0,1,'2026-12-08 03:24:25.099982'),(5,'',NULL,0,'smartq_sample_4','Ananya Kulkarni','','',0,1,'2026-12-08 03:24:25.105521'),(6,'',NULL,0,'smartq_sample_5','Vihaan Deshmukh','','',0,1,'2026-12-08 03:24:25.110939'),(7,'',NULL,0,'smartq_sample_6','Sara Khan','','',0,1,'2026-12-08 03:24:25.116885'),(8,'',NULL,0,'smartq_sample_7','Aditya More','','',0,1,'2026-12-08 03:24:25.122617'),(9,'',NULL,0,'smartq_sample_8','Meera Joshi','','',0,1,'2026-12-08 03:24:25.127458'),(10,'!dpahbCFStCXK1ZjJcNrwsURfsyg3Em4wjYZml9Op',NULL,0,'smartq_guest_ojm6s7cd6rrzy1s34vrrgk6dxn0mmkjq','Guest MKJQ','','',0,1,'2026-12-08 03:26:42.324024'),(11,'pbkdf2_sha256$1000000$kmeQWiChnf0wnGY94mOsmw$yGMeizCKp7079i3Uw7TAufraGzfNtsCMCm4ElJ+efdk=','2026-12-08 07:37:23.969288',1,'root','','','admin@gmail.com',1,1,'2026-12-08 07:37:03.481764'),(12,'!uGP8WvwAbjyOztiefWw5AyJZ65AxRXODC4QlzzjN',NULL,0,'smartq_guest_2wen6hw6q89j4h1fxg6jgqpd6lqo6snb','Guest 6SNB','','',0,1,'2026-12-09 12:11:31.074623');
/*!40000 ALTER TABLE `auth_user` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `auth_user_groups`
--

DROP TABLE IF EXISTS `auth_user_groups`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `auth_user_groups` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `user_id` int NOT NULL,
  `group_id` int NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `auth_user_groups_user_id_group_id_94350c0c_uniq` (`user_id`,`group_id`),
  KEY `auth_user_groups_group_id_97559544_fk_auth_group_id` (`group_id`),
  CONSTRAINT `auth_user_groups_group_id_97559544_fk_auth_group_id` FOREIGN KEY (`group_id`) REFERENCES `auth_group` (`id`),
  CONSTRAINT `auth_user_groups_user_id_6a12ed8b_fk_auth_user_id` FOREIGN KEY (`user_id`) REFERENCES `auth_user` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `auth_user_groups`
--

LOCK TABLES `auth_user_groups` WRITE;
/*!40000 ALTER TABLE `auth_user_groups` DISABLE KEYS */;
/*!40000 ALTER TABLE `auth_user_groups` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `auth_user_user_permissions`
--

DROP TABLE IF EXISTS `auth_user_user_permissions`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `auth_user_user_permissions` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `user_id` int NOT NULL,
  `permission_id` int NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `auth_user_user_permissions_user_id_permission_id_14a6b632_uniq` (`user_id`,`permission_id`),
  KEY `auth_user_user_permi_permission_id_1fbb5f2c_fk_auth_perm` (`permission_id`),
  CONSTRAINT `auth_user_user_permi_permission_id_1fbb5f2c_fk_auth_perm` FOREIGN KEY (`permission_id`) REFERENCES `auth_permission` (`id`),
  CONSTRAINT `auth_user_user_permissions_user_id_a95ead1b_fk_auth_user_id` FOREIGN KEY (`user_id`) REFERENCES `auth_user` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `auth_user_user_permissions`
--

LOCK TABLES `auth_user_user_permissions` WRITE;
/*!40000 ALTER TABLE `auth_user_user_permissions` DISABLE KEYS */;
/*!40000 ALTER TABLE `auth_user_user_permissions` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `django_admin_log`
--

DROP TABLE IF EXISTS `django_admin_log`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `django_admin_log` (
  `id` int NOT NULL AUTO_INCREMENT,
  `action_time` datetime(6) NOT NULL,
  `object_id` longtext,
  `object_repr` varchar(200) NOT NULL,
  `action_flag` smallint unsigned NOT NULL,
  `change_message` longtext NOT NULL,
  `content_type_id` int DEFAULT NULL,
  `user_id` int NOT NULL,
  PRIMARY KEY (`id`),
  KEY `django_admin_log_content_type_id_c4bce8eb_fk_django_co` (`content_type_id`),
  KEY `django_admin_log_user_id_c564eba6_fk_auth_user_id` (`user_id`),
  CONSTRAINT `django_admin_log_content_type_id_c4bce8eb_fk_django_co` FOREIGN KEY (`content_type_id`) REFERENCES `django_content_type` (`id`),
  CONSTRAINT `django_admin_log_user_id_c564eba6_fk_auth_user_id` FOREIGN KEY (`user_id`) REFERENCES `auth_user` (`id`),
  CONSTRAINT `django_admin_log_chk_1` CHECK ((`action_flag` >= 0))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `django_admin_log`
--

LOCK TABLES `django_admin_log` WRITE;
/*!40000 ALTER TABLE `django_admin_log` DISABLE KEYS */;
/*!40000 ALTER TABLE `django_admin_log` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `django_content_type`
--

DROP TABLE IF EXISTS `django_content_type`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `django_content_type` (
  `id` int NOT NULL AUTO_INCREMENT,
  `app_label` varchar(100) NOT NULL,
  `model` varchar(100) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `django_content_type_app_label_model_76bd3d3b_uniq` (`app_label`,`model`)
) ENGINE=InnoDB AUTO_INCREMENT=9 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `django_content_type`
--

LOCK TABLES `django_content_type` WRITE;
/*!40000 ALTER TABLE `django_content_type` DISABLE KEYS */;
INSERT INTO `django_content_type` VALUES (1,'admin','logentry'),(3,'auth','group'),(2,'auth','permission'),(4,'auth','user'),(5,'contenttypes','contenttype'),(8,'queueapp','dailytokencounter'),(7,'queueapp','queuetoken'),(6,'sessions','session');
/*!40000 ALTER TABLE `django_content_type` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `django_migrations`
--

DROP TABLE IF EXISTS `django_migrations`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `django_migrations` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `app` varchar(255) NOT NULL,
  `name` varchar(255) NOT NULL,
  `applied` datetime(6) NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=22 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `django_migrations`
--

LOCK TABLES `django_migrations` WRITE;
/*!40000 ALTER TABLE `django_migrations` DISABLE KEYS */;
INSERT INTO `django_migrations` VALUES (1,'contenttypes','0001_initial','2026-12-07 16:20:11.791146'),(2,'auth','0001_initial','2026-12-07 16:20:12.410068'),(3,'admin','0001_initial','2026-12-07 16:20:12.621281'),(4,'admin','0002_logentry_remove_auto_add','2026-12-07 16:20:12.632336'),(5,'admin','0003_logentry_add_action_flag_choices','2026-12-07 16:20:12.638451'),(6,'contenttypes','0002_remove_content_type_name','2026-12-07 16:20:12.773815'),(7,'auth','0002_alter_permission_name_max_length','2026-12-07 16:20:12.840316'),(8,'auth','0003_alter_user_email_max_length','2026-12-07 16:20:12.863941'),(9,'auth','0004_alter_user_username_opts','2026-12-07 16:20:12.870002'),(10,'auth','0005_alter_user_last_login_null','2026-12-07 16:20:12.928397'),(11,'auth','0006_require_contenttypes_0002','2026-12-07 16:20:12.930748'),(12,'auth','0007_alter_validators_add_error_messages','2026-12-07 16:20:12.937747'),(13,'auth','0008_alter_user_username_max_length','2026-12-07 16:20:12.994536'),(14,'auth','0009_alter_user_last_name_max_length','2026-12-07 16:20:13.055135'),(15,'auth','0010_alter_group_name_max_length','2026-12-07 16:20:13.073947'),(16,'auth','0011_update_proxy_permissions','2026-12-07 16:20:13.081947'),(17,'auth','0012_alter_user_first_name_max_length','2026-12-07 16:20:13.136573'),(18,'queueapp','0001_initial','2026-12-07 16:20:13.237748'),(19,'sessions','0001_initial','2026-12-07 16:20:13.269994'),(20,'queueapp','0002_dailycounter_demo_index','2026-12-08 05:08:49.870159'),(21,'queueapp','0003_token_date_unique','2026-12-08 05:17:35.813837');
/*!40000 ALTER TABLE `django_migrations` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `django_session`
--

DROP TABLE IF EXISTS `django_session`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `django_session` (
  `session_key` varchar(40) NOT NULL,
  `session_data` longtext NOT NULL,
  `expire_date` datetime(6) NOT NULL,
  PRIMARY KEY (`session_key`),
  KEY `django_session_expire_date_a5c62663` (`expire_date`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `django_session`
--

LOCK TABLES `django_session` WRITE;
/*!40000 ALTER TABLE `django_session` DISABLE KEYS */;
INSERT INTO `django_session` VALUES ('2wen6hw6q89j4h1fxg6jgqpd6lqo6snb','.eJxVjMsOgjAQAP9lz6ShDx7l6N0vMKbZ7hZBtI20nIz_bkg46HVmMm9wuJXJbTmsbmYYQEqofqFHWkLcDd8x3pKgFMs6e7En4rBZnBOHx-lo_wYT5gkG6KQlr4mRWxw11mMfWmNY-9EE0hal72zTWk2k2BvLUpFtJNe-ZtNraaCC_MS1vFxJS4hu5gzDRanr5wvmO0EG:1xbGWB:gggZrpOUsNPZg1mNIS3GArK53pQNvwGRg2QMZpmLxHY','2026-12-23 12:11:31.137865');
/*!40000 ALTER TABLE `django_session` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `queueapp_dailytokencounter`
--

DROP TABLE IF EXISTS `queueapp_dailytokencounter`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `queueapp_dailytokencounter` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `date` date NOT NULL,
  `last_number` int unsigned NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `date` (`date`),
  CONSTRAINT `queueapp_dailytokencounter_chk_1` CHECK ((`last_number` >= 0))
) ENGINE=InnoDB AUTO_INCREMENT=3 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `queueapp_dailytokencounter`
--

LOCK TABLES `queueapp_dailytokencounter` WRITE;
/*!40000 ALTER TABLE `queueapp_dailytokencounter` DISABLE KEYS */;
INSERT INTO `queueapp_dailytokencounter` VALUES (1,'2026-12-08',20),(2,'2026-12-09',1);
/*!40000 ALTER TABLE `queueapp_dailytokencounter` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `queueapp_queuetoken`
--

DROP TABLE IF EXISTS `queueapp_queuetoken`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `queueapp_queuetoken` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `token_number` int unsigned NOT NULL,
  `service` varchar(40) NOT NULL,
  `description` varchar(250) NOT NULL,
  `status` varchar(12) NOT NULL,
  `priority` varchar(10) NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `called_at` datetime(6) DEFAULT NULL,
  `completed_at` datetime(6) DEFAULT NULL,
  `student_id` int NOT NULL,
  `is_demo` tinyint(1) NOT NULL,
  `token_date` date NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `unique_token_per_campus_day` (`token_date`,`token_number`),
  KEY `queueapp_queuetoken_student_id_5cd1ea50_fk_auth_user_id` (`student_id`),
  KEY `queueapp_que_status_6bb12d_idx` (`status`,`priority`,`created_at`),
  KEY `queueapp_queuetoken_is_demo_e73b7f59` (`is_demo`),
  CONSTRAINT `queueapp_queuetoken_student_id_5cd1ea50_fk_auth_user_id` FOREIGN KEY (`student_id`) REFERENCES `auth_user` (`id`),
  CONSTRAINT `queueapp_queuetoken_chk_1` CHECK ((`token_number` >= 0))
) ENGINE=InnoDB AUTO_INCREMENT=23 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `queueapp_queuetoken`
--

LOCK TABLES `queueapp_queuetoken` WRITE;
/*!40000 ALTER TABLE `queueapp_queuetoken` DISABLE KEYS */;
INSERT INTO `queueapp_queuetoken` VALUES (1,1,'Bonafide Certificate','Urgent documnet request','WAITING','HIGH','2026-12-07 16:22:13.993712',NULL,NULL,1,0,'2026-12-07'),(2,1,'Bonafide Certificate','Synthetic demonstration record','COMPLETED','NORMAL','2026-12-08 03:03:25.059701','2026-12-08 05:22:30.290831','2026-12-08 05:22:33.226270',2,0,'2026-12-08'),(3,2,'Fee Related','Synthetic demonstration record','COMPLETED','NORMAL','2026-12-08 03:06:25.059701','2026-12-08 05:22:33.226270','2026-12-08 05:22:35.250988',3,0,'2026-12-08'),(4,3,'Leaving Certificate','Synthetic demonstration record','COMPLETED','HIGH','2026-12-08 03:09:25.059701','2026-12-08 05:19:47.437606','2026-12-08 05:22:24.077005',4,0,'2026-12-08'),(5,4,'Admission Enquiry','Synthetic demonstration record','COMPLETED','NORMAL','2026-12-08 03:12:25.059701','2026-12-08 03:12:25.059701','2026-12-08 05:19:47.437606',5,0,'2026-12-08'),(6,5,'Other','Synthetic demonstration record','COMPLETED','NORMAL','2026-12-08 03:15:25.059701',NULL,'2026-12-08 03:15:25.059701',6,0,'2026-12-08'),(7,6,'Bonafide Certificate','Synthetic demonstration record','COMPLETED','NORMAL','2026-12-08 03:18:25.059701','2026-12-08 05:22:35.250988','2026-12-08 05:22:37.055324',7,0,'2026-12-08'),(8,7,'Fee Related','Synthetic demonstration record','COMPLETED','NORMAL','2026-12-08 03:21:25.059701',NULL,'2026-12-08 03:21:25.059701',8,0,'2026-12-08'),(9,8,'Admission Enquiry','Synthetic demonstration record','COMPLETED','NORMAL','2026-12-08 03:24:25.059701','2026-12-08 05:22:37.055324','2026-12-08 05:23:59.134104',9,0,'2026-12-08'),(10,9,'Bonafide Certificate','Urgent documnet request','CANCELLED','HIGH','2026-12-08 03:26:42.330324',NULL,NULL,10,0,'2026-12-08'),(11,10,'Admission Enquiry','Urgent documnet request','CANCELLED','HIGH','2026-12-08 03:27:09.909854',NULL,NULL,10,0,'2026-12-08'),(12,11,'Bonafide Certificate','Urgent documnet request','CANCELLED','HIGH','2026-12-08 03:28:51.605637',NULL,NULL,10,0,'2026-12-08'),(13,12,'Fee Related','Urgent documnet request','COMPLETED','HIGH','2026-12-08 05:20:28.658868','2026-12-08 05:22:24.077005','2026-12-08 05:23:10.004456',10,0,'2026-12-08'),(14,13,'Leaving Certificate','Urgent documnet request','COMPLETED','HIGH','2026-12-08 05:23:46.038706','2026-12-08 05:25:51.938417','2026-12-08 05:26:26.355898',10,0,'2026-12-08'),(15,14,'Bonafide Certificate','Urgent documnet request','COMPLETED','HIGH','2026-12-08 05:26:23.394996','2026-12-08 05:38:40.319221','2026-12-08 05:49:39.999423',10,0,'2026-12-08'),(16,15,'Bonafide Certificate','for scholorship','COMPLETED','NORMAL','2026-12-08 06:09:03.091608','2026-12-08 06:10:11.008374','2026-12-08 06:16:46.831142',10,0,'2026-12-08'),(17,16,'Leaving Certificate','for admission process','COMPLETED','NORMAL','2026-12-08 06:09:25.388438','2026-12-08 06:16:46.831142','2026-12-08 06:17:01.378547',10,0,'2026-12-08'),(18,17,'Fee Related','pending fees','COMPLETED','NORMAL','2026-12-08 06:09:40.894394',NULL,'2026-12-08 07:01:18.034892',10,0,'2026-12-08'),(19,18,'Admission Enquiry','for admission process','COMPLETED','NORMAL','2026-12-08 07:08:45.135074','2026-12-08 07:08:55.346790','2026-12-08 07:13:16.980645',10,0,'2026-12-08'),(20,19,'Leaving Certificate','for documnet verification','COMPLETED','NORMAL','2026-12-08 07:17:49.684031','2026-12-08 07:17:57.629523','2026-12-08 07:18:25.010315',10,0,'2026-12-08'),(21,20,'Leaving Certificate','Urgent documnet request','COMPLETED','HIGH','2026-12-08 07:21:53.203927','2026-12-08 07:21:56.923697','2026-12-08 07:22:17.776551',10,0,'2026-12-08'),(22,1,'Leaving Certificate','','WAITING','NORMAL','2026-12-09 12:11:31.123109',NULL,NULL,12,0,'2026-12-09');
/*!40000 ALTER TABLE `queueapp_queuetoken` ENABLE KEYS */;
UNLOCK TABLES;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2026-12-09 18:20:51

SET FOREIGN_KEY_CHECKS=0;

CREATE TABLE `oda_tipi` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `tip_adi` varchar(50) NOT NULL,
  `kapasite` int(11) NOT NULL,
  `aciklama` longtext DEFAULT NULL,
  `temel_fiyat` decimal(10,2) NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=5 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

CREATE TABLE `oda` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `oda_numarasi` varchar(10) NOT NULL,
  `kat` int(11) NOT NULL,
  `durum` varchar(20) NOT NULL,
  `oda_tipi_id` bigint(20) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `oda_numarasi` (`oda_numarasi`),
  KEY `oda_oda_tipi_id_7c9d2cd7_fk_oda_tipi_id` (`oda_tipi_id`),
  CONSTRAINT `oda_oda_tipi_id_7c9d2cd7_fk_oda_tipi_id` FOREIGN KEY (`oda_tipi_id`) REFERENCES `oda_tipi` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=21 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

CREATE TABLE `sezon_fiyati` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `baslangic_tarihi` date NOT NULL,
  `bitis_tarihi` date NOT NULL,
  `gecelik_fiyat` decimal(10,2) NOT NULL,
  `oda_tipi_id` bigint(20) NOT NULL,
  PRIMARY KEY (`id`),
  KEY `sezon_fiyati_oda_tipi_id_0a96414a_fk_oda_tipi_id` (`oda_tipi_id`),
  CONSTRAINT `sezon_fiyati_oda_tipi_id_0a96414a_fk_oda_tipi_id` FOREIGN KEY (`oda_tipi_id`) REFERENCES `oda_tipi` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=9 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

CREATE TABLE `misafir` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `ad` varchar(50) NOT NULL,
  `soyad` varchar(50) NOT NULL,
  `tc_pasaport_no` varchar(20) NOT NULL,
  `telefon` varchar(20) NOT NULL,
  `eposta` varchar(254) NOT NULL,
  `dogum_tarihi` date DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `tc_pasaport_no` (`tc_pasaport_no`),
  UNIQUE KEY `eposta` (`eposta`)
) ENGINE=InnoDB AUTO_INCREMENT=56 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

CREATE TABLE `personel` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `ad` varchar(50) NOT NULL,
  `soyad` varchar(50) NOT NULL,
  `gorev` varchar(30) NOT NULL,
  `ise_giris_tarihi` date NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=6 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

CREATE TABLE `kullanici` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `kullanici_adi` varchar(50) NOT NULL,
  `sifre` varchar(255) NOT NULL,
  `rol` varchar(20) NOT NULL,
  `misafir_id` bigint(20) DEFAULT NULL,
  `personel_id` bigint(20) DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `kullanici_adi` (`kullanici_adi`),
  KEY `kullanici_misafir_id_f885f24b_fk_misafir_id` (`misafir_id`),
  KEY `kullanici_personel_id_c85c505b_fk_personel_id` (`personel_id`),
  CONSTRAINT `kullanici_misafir_id_f885f24b_fk_misafir_id` FOREIGN KEY (`misafir_id`) REFERENCES `misafir` (`id`),
  CONSTRAINT `kullanici_personel_id_c85c505b_fk_personel_id` FOREIGN KEY (`personel_id`) REFERENCES `personel` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

CREATE TABLE `rezervasyon` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `giris_tarihi` date NOT NULL,
  `cikis_tarihi` date NOT NULL,
  `kisi_sayisi` int(11) NOT NULL,
  `durum` varchar(20) NOT NULL,
  `olusturma_tarihi` datetime(6) NOT NULL,
  `misafir_id` bigint(20) NOT NULL,
  `oda_id` bigint(20) NOT NULL,
  PRIMARY KEY (`id`),
  KEY `rezervasyon_misafir_id_2c7e475f_fk_misafir_id` (`misafir_id`),
  KEY `rezervasyon_giris_tarihi_5b917656` (`giris_tarihi`),
  KEY `rezervasyon_cikis_tarihi_bdc22739` (`cikis_tarihi`),
  KEY `idx_rez_oda_tarih` (`oda_id`,`giris_tarihi`,`cikis_tarihi`),
  CONSTRAINT `rezervasyon_misafir_id_2c7e475f_fk_misafir_id` FOREIGN KEY (`misafir_id`) REFERENCES `misafir` (`id`),
  CONSTRAINT `rezervasyon_oda_id_41631cdf_fk_oda_id` FOREIGN KEY (`oda_id`) REFERENCES `oda` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=209 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

CREATE TABLE `konaklama` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `gercek_giris_zamani` datetime(6) DEFAULT NULL,
  `gercek_cikis_zamani` datetime(6) DEFAULT NULL,
  `personel_id` bigint(20) DEFAULT NULL,
  `rezervasyon_id` bigint(20) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `rezervasyon_id` (`rezervasyon_id`),
  KEY `konaklama_personel_id_a1f1c657_fk_personel_id` (`personel_id`),
  CONSTRAINT `konaklama_personel_id_a1f1c657_fk_personel_id` FOREIGN KEY (`personel_id`) REFERENCES `personel` (`id`),
  CONSTRAINT `konaklama_rezervasyon_id_0ae60662_fk_rezervasyon_id` FOREIGN KEY (`rezervasyon_id`) REFERENCES `rezervasyon` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=186 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

CREATE TABLE `ek_hizmet` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `hizmet_adi` varchar(100) NOT NULL,
  `birim_fiyat` decimal(10,2) NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=6 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

CREATE TABLE `konaklama_hizmeti` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `adet` int(11) NOT NULL,
  `tarih` datetime(6) NOT NULL,
  `ek_hizmet_id` bigint(20) NOT NULL,
  `konaklama_id` bigint(20) NOT NULL,
  PRIMARY KEY (`id`),
  KEY `konaklama_hizmeti_ek_hizmet_id_55d9470c_fk_ek_hizmet_id` (`ek_hizmet_id`),
  KEY `konaklama_hizmeti_konaklama_id_65279a65_fk_konaklama_id` (`konaklama_id`),
  CONSTRAINT `konaklama_hizmeti_ek_hizmet_id_55d9470c_fk_ek_hizmet_id` FOREIGN KEY (`ek_hizmet_id`) REFERENCES `ek_hizmet` (`id`),
  CONSTRAINT `konaklama_hizmeti_konaklama_id_65279a65_fk_konaklama_id` FOREIGN KEY (`konaklama_id`) REFERENCES `konaklama` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=116 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

CREATE TABLE `odeme` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `tutar` decimal(10,2) NOT NULL,
  `odeme_turu` varchar(20) NOT NULL,
  `tarih` datetime(6) NOT NULL,
  `konaklama_id` bigint(20) NOT NULL,
  PRIMARY KEY (`id`),
  KEY `odeme_konaklama_id_856116bc_fk_konaklama_id` (`konaklama_id`),
  KEY `idx_odeme_tarih` (`tarih`),
  CONSTRAINT `odeme_konaklama_id_856116bc_fk_konaklama_id` FOREIGN KEY (`konaklama_id`) REFERENCES `konaklama` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=186 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

CREATE TABLE `temizlik_kaydi` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `tarih` datetime(6) NOT NULL,
  `durum` varchar(30) NOT NULL,
  `oda_id` bigint(20) NOT NULL,
  `personel_id` bigint(20) DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `temizlik_kaydi_oda_id_c4bd9cb1_fk_oda_id` (`oda_id`),
  KEY `temizlik_kaydi_personel_id_06675baa_fk_personel_id` (`personel_id`),
  CONSTRAINT `temizlik_kaydi_oda_id_c4bd9cb1_fk_oda_id` FOREIGN KEY (`oda_id`) REFERENCES `oda` (`id`),
  CONSTRAINT `temizlik_kaydi_personel_id_06675baa_fk_personel_id` FOREIGN KEY (`personel_id`) REFERENCES `personel` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=26 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

CREATE TABLE `islem_log` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `tablo_adi` varchar(50) NOT NULL,
  `islem_turu` varchar(20) NOT NULL,
  `kayit_id` int(11) NOT NULL,
  `aciklama` longtext NOT NULL,
  `tarih` datetime(6) NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=394 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

SET FOREIGN_KEY_CHECKS=1;

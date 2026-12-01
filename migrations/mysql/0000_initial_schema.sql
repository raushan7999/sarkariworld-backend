-- MySQL 8.4 schema for the four tables this API reads and writes.
--
-- Ported from the Prisma-managed Postgres schema. Differences that matter:
--
-- * Timestamps are DATETIME holding IST wall-clock time, exactly as the
--   Postgres `timestamp without time zone` columns did. The two former
--   `timestamptz` columns (Article.published_at, User.session_invalidated_at)
--   are also stored as IST wall-clock; the ORM re-attaches the offset on read
--   (see `src/db/types.py`).
-- * jsonb and text[] become JSON.
-- * Postgres enums become inline ENUMs with the same labels in the same order.
-- * Unique text columns become VARCHAR so they can be indexed. Identifiers that
--   Postgres compared case-sensitively (slug, url, google id, api keys) use
--   utf8mb4_bin so uniqueness and equality stay case-sensitive.
-- * `title_search` (tsvector) is gone: search ranking is done in Python, see
--   `services/articles.search_published`. `title_normalized` stays as a stored
--   generated column with the same expression.

CREATE TABLE `Article` (
    `id`                 INT          NOT NULL AUTO_INCREMENT,
    `title`              TEXT         NOT NULL DEFAULT ('Untitled'),
    `description`        TEXT         NOT NULL DEFAULT (''),
    `slug`               VARCHAR(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_bin NOT NULL,
    `category`           ENUM('latest_job','admit_card','result','answer_key','admission','syllabus','scholarship','tender','sarkari_website','sarkari_mobile_app','blog') NOT NULL DEFAULT 'blog',
    `html_content`       LONGTEXT     NOT NULL DEFAULT (''),
    `article_status`     ENUM('draft','published','archived') NOT NULL DEFAULT 'draft',
    `published_at`       DATETIME(6)  NULL,
    `created_at`         DATETIME(3)  NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
    `updated_at`         DATETIME(3)  NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
    `author_id`          TEXT         NULL,
    `author_name`        TEXT         NULL,
    `instagram_post_url` JSON         NOT NULL DEFAULT (JSON_ARRAY()),
    `youtube_video_url`  JSON         NOT NULL DEFAULT (JSON_ARRAY()),
    `faq`                JSON         NOT NULL DEFAULT (JSON_ARRAY()),
    `cover_image_url`    TEXT         NULL,
    `links`              JSON         NOT NULL DEFAULT (JSON_ARRAY()),
    `search_keyword`     JSON         NOT NULL DEFAULT (JSON_ARRAY()),
    `meta_description`   VARCHAR(160) NULL,
    `meta_title`         VARCHAR(60)  NULL,
    `title_normalized`   TEXT GENERATED ALWAYS AS (
        LOWER(REGEXP_REPLACE(COALESCE(`title`, ''), '[^a-zA-Z0-9 ]+', ' '))
    ) STORED,
    PRIMARY KEY (`id`),
    UNIQUE KEY `Article_slug_key` (`slug`),
    KEY `Article_article_status_category_published_at_idx` (`article_status`, `category`, `published_at` DESC),
    KEY `Article_created_at_idx` (`created_at` DESC),
    KEY `Article_published_at_idx` (`published_at`),
    KEY `Article_updated_at_idx` (`updated_at` DESC),
    KEY `Article_status_category_created_at_idx` (`article_status`, `category`, `created_at` DESC),
    CONSTRAINT `Article_instagram_post_url_shape_check` CHECK (JSON_TYPE(`instagram_post_url`) = 'ARRAY'),
    CONSTRAINT `Article_youtube_video_url_shape_check` CHECK (JSON_TYPE(`youtube_video_url`) = 'ARRAY'),
    CONSTRAINT `Article_faq_shape_check` CHECK (JSON_TYPE(`faq`) = 'ARRAY'),
    CONSTRAINT `Article_links_shape_check` CHECK (JSON_TYPE(`links`) = 'ARRAY' AND JSON_LENGTH(`links`) <= 24),
    CONSTRAINT `Article_search_keyword_shape_check` CHECK (JSON_TYPE(`search_keyword`) = 'ARRAY')
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `User` (
    `id`                     INT          NOT NULL AUTO_INCREMENT,
    `name`                   VARCHAR(100) NOT NULL,
    `email`                  VARCHAR(255) NOT NULL,
    `mobile`                 VARCHAR(10)  NULL,
    `city`                   VARCHAR(100) NULL,
    `created_at`             DATETIME(3)  NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
    `updated_at`             DATETIME(3)  NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
    `auth_provider`          VARCHAR(32)  NOT NULL DEFAULT 'google',
    `google_id`              VARCHAR(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_bin NULL,
    `last_login_at`          DATETIME(3)  NULL,
    `picture_url`            TEXT         NULL,
    `role`                   ENUM('user','admin','editor') NOT NULL DEFAULT 'user',
    `api_key`                VARCHAR(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_bin NULL,
    `session_invalidated_at` DATETIME(6)  NULL,
    `other_email`            VARCHAR(255) NULL,
    `other_mobile`           VARCHAR(10)  NULL,
    `district`               VARCHAR(100) NULL,
    `pin`                    CHAR(6)      NULL,
    `address`                VARCHAR(500) NULL,
    `state`                  ENUM('andhra_pradesh','arunachal_pradesh','assam','bihar','chhattisgarh','goa','gujarat','haryana','himachal_pradesh','jharkhand','karnataka','kerala','madhya_pradesh','maharashtra','manipur','meghalaya','mizoram','nagaland','odisha','punjab','rajasthan','sikkim','tamil_nadu','telangana','tripura','uttar_pradesh','uttarakhand','west_bengal','andaman_and_nicobar_islands','chandigarh','dadra_and_nagar_haveli_and_daman_and_diu','delhi','jammu_and_kashmir','ladakh','lakshadweep','puducherry') NULL,
    `api_key_prefix`         VARCHAR(64)  CHARACTER SET utf8mb4 COLLATE utf8mb4_bin NULL,
    `api_key_hash`           TEXT         NULL,
    `api_key_name`           TEXT         NULL,
    `api_key_created_at`     DATETIME(6)  NULL,
    `api_key_last_used_at`   DATETIME(6)  NULL,
    `api_key_revoked_at`     DATETIME(6)  NULL,
    PRIMARY KEY (`id`),
    UNIQUE KEY `User_email_key` (`email`),
    UNIQUE KEY `User_other_email_key` (`other_email`),
    UNIQUE KEY `User_google_id_key` (`google_id`),
    UNIQUE KEY `User_api_key_key` (`api_key`),
    UNIQUE KEY `User_api_key_prefix_key` (`api_key_prefix`),
    KEY `User_created_at_idx` (`created_at` DESC),
    KEY `User_last_login_at_idx` (`last_login_at` DESC),
    KEY `User_mobile_idx` (`mobile`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `Bookmark` (
    `id`         INT         NOT NULL AUTO_INCREMENT,
    `user_id`    INT         NOT NULL,
    `article_id` INT         NOT NULL,
    `created_at` DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
    PRIMARY KEY (`id`),
    UNIQUE KEY `Bookmark_user_article_unique` (`user_id`, `article_id`),
    KEY `Bookmark_user_id_created_at_idx` (`user_id`, `created_at` DESC),
    KEY `Bookmark_article_id_idx` (`article_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `WebUrl` (
    `id`             INT          NOT NULL AUTO_INCREMENT,
    `url`            VARCHAR(768) CHARACTER SET utf8mb4 COLLATE utf8mb4_bin NOT NULL,
    `title`          TEXT         NOT NULL DEFAULT (''),
    `domain`         VARCHAR(255) NOT NULL DEFAULT '',
    `last_viewed_at` DATETIME(3)  NULL,
    `created_at`     DATETIME(3)  NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
    `updated_at`     DATETIME(3)  NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
    PRIMARY KEY (`id`),
    UNIQUE KEY `WebUrl_url_key` (`url`),
    KEY `WebUrl_created_at_idx` (`created_at` DESC),
    KEY `WebUrl_domain_idx` (`domain`),
    KEY `WebUrl_last_viewed_at_idx` (`last_viewed_at`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

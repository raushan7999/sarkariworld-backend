/*
 * Portal redesign: structured job facts, tracker stages, and the console's
 * home page, adverts, sponsors, reported mistakes and notifications.
 *
 * Additive only. Every new Article column is nullable or has a default, so the
 * previous API build keeps working against this schema and can be rolled back
 * to without undoing the migration.
 *
 * Take a mysqldump first. Apply once, before deploying the matching API build.
 */

ALTER TABLE `Article`
    ADD COLUMN `total_posts`         INT          NULL,
    ADD COLUMN `qualification`       VARCHAR(160) NULL,
    ADD COLUMN `location`            VARCHAR(120) NULL,
    ADD COLUMN `apply_start_date`    DATE         NULL,
    ADD COLUMN `apply_last_date`     DATE         NULL,
    ADD COLUMN `last_date_tentative` TINYINT(1)   NOT NULL DEFAULT 0,
    ADD COLUMN `key_dates`           JSON         NOT NULL DEFAULT (JSON_ARRAY()),
    ADD KEY `Article_status_last_date_idx` (`article_status`, `apply_last_date`),
    ADD CONSTRAINT `Article_key_dates_shape_check` CHECK (JSON_TYPE(`key_dates`) = 'ARRAY');

ALTER TABLE `Bookmark`
    ADD COLUMN `stage` ENUM('saved','applied','admit_card','exam','result') NOT NULL DEFAULT 'saved';

CREATE TABLE `SiteSetting` (
    `key`        VARCHAR(64) CHARACTER SET utf8mb4 COLLATE utf8mb4_bin NOT NULL,
    `value`      JSON        NOT NULL,
    `updated_at` DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
    PRIMARY KEY (`key`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `Sponsor` (
    `id`         INT           NOT NULL AUTO_INCREMENT,
    `name`       VARCHAR(80)   NOT NULL,
    `slot`       VARCHAR(40)   NOT NULL,
    `url`        VARCHAR(2048) NOT NULL,
    `start_date` DATE          NOT NULL,
    `end_date`   DATE          NOT NULL,
    `created_at` DATETIME(3)   NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
    PRIMARY KEY (`id`),
    KEY `Sponsor_dates_idx` (`start_date`, `end_date`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

/* `article_id` has no foreign key, like Bookmark: articles can be deleted. */
CREATE TABLE `ArticleReport` (
    `id`         INT          NOT NULL AUTO_INCREMENT,
    `article_id` INT          NOT NULL,
    `message`    VARCHAR(600) NOT NULL,
    `closed`     TINYINT(1)   NOT NULL DEFAULT 0,
    `created_at` DATETIME(3)  NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
    PRIMARY KEY (`id`),
    KEY `ArticleReport_closed_created_at_idx` (`closed`, `created_at` DESC),
    KEY `ArticleReport_article_id_created_at_idx` (`article_id`, `created_at` DESC)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `Notification` (
    `id`         INT          NOT NULL AUTO_INCREMENT,
    `title`      VARCHAR(65)  NOT NULL,
    `body`       VARCHAR(180) NOT NULL,
    `audience`   ENUM('category','saved','all') NOT NULL,
    `slug`       VARCHAR(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_bin NOT NULL,
    `sent_by`    INT          NOT NULL,
    `created_at` DATETIME(3)  NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
    PRIMARY KEY (`id`),
    KEY `Notification_created_at_idx` (`created_at` DESC)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

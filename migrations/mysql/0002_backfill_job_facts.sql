/*
 * Job facts for the articles that were live on 27 December 2026, read from each
 * article's own text. Run once, after 0001_portal_redesign.sql.
 *
 * Only empty fields are filled, so anything typed in the console is kept and
 * running this twice changes nothing. `updated_at` is left alone: the pages did
 * not change for readers, and search engines are told that date.
 */

START TRANSACTION;

UPDATE Article SET
  total_posts = COALESCE(total_posts, 389),
  key_dates = IF(COALESCE(JSON_LENGTH(key_dates), 0) = 0, CAST('[{"label": "Admit card", "date": "2026-10-14"}, {"label": "CBT day 1 (tentative)", "date": "2026-10-21"}, {"label": "CBT day 2 (tentative)", "date": "2026-10-26"}]' AS JSON), key_dates),
  updated_at = updated_at
WHERE slug = 'aai-manager-junior-executive-admit-card-2026';

UPDATE Article SET
  key_dates = IF(COALESCE(JSON_LENGTH(key_dates), 0) = 0, CAST('[{"label": "AIAPGET exam", "date": "2026-08-22"}, {"label": "Result", "date": "2026-09-18"}]' AS JSON), key_dates),
  updated_at = updated_at
WHERE slug = 'aiapget-2026-result-score-card';

UPDATE Article SET
  qualification = COALESCE(qualification, 'Diploma or degree student, AICTE institution'),
  apply_last_date = COALESCE(apply_last_date, '2026-10-31'),
  updated_at = updated_at
WHERE slug = 'aicte-pragati-saksham-swanath-scholarship-2026-27';

UPDATE Article SET
  total_posts = COALESCE(total_posts, 2218),
  key_dates = IF(COALESCE(JSON_LENGTH(key_dates), 0) = 0, CAST('[{"label": "Stage-II admit card", "date": "2026-09-25"}, {"label": "Stage-II (Mains) exam", "date": "2026-09-30"}]' AS JSON), key_dates),
  updated_at = updated_at
WHERE slug = 'aiims-norcet-11-stage-2-admit-card-2026';

UPDATE Article SET
  qualification = COALESCE(qualification, 'In or passed Class 5 (VI) or Class 8 (IX)'),
  key_dates = IF(COALESCE(JSON_LENGTH(key_dates), 0) = 0, CAST('[{"label": "Written exam (tentative)", "date": "2027-01-31"}]' AS JSON), key_dates),
  updated_at = updated_at
WHERE slug = 'aissee-2027-sainik-school-admission-class-6-9';

UPDATE Article SET
  total_posts = COALESCE(total_posts, 892),
  qualification = COALESCE(qualification, 'Varies by post'),
  location = COALESCE(location, 'Andhra Pradesh'),
  apply_start_date = COALESCE(apply_start_date, '2026-10-06'),
  apply_last_date = COALESCE(apply_last_date, '2026-11-05'),
  key_dates = IF(COALESCE(JSON_LENGTH(key_dates), 0) = 0, CAST('[{"label": "Batch 1 (Group-I) applications close", "date": "2026-10-27"}, {"label": "Batch 2 applications close", "date": "2026-10-29"}, {"label": "Batch 3 applications close", "date": "2026-11-02"}]' AS JSON), key_dates),
  updated_at = updated_at
WHERE slug = 'appsc-recruitment-2026-892-posts-group-1';

UPDATE Article SET
  qualification = COALESCE(qualification, 'UG: 12th with science; PG: AYUSH degree'),
  location = COALESCE(location, 'Nepal'),
  apply_last_date = COALESCE(apply_last_date, '2026-05-15'),
  key_dates = IF(COALESCE(JSON_LENGTH(key_dates), 0) = 0, CAST('[{"label": "Physical documents deadline", "date": "2026-05-18"}]' AS JSON), key_dates),
  updated_at = updated_at
WHERE slug = 'ayush-scholarship-iccr-2026-27';

UPDATE Article SET
  apply_last_date = COALESCE(apply_last_date, '2026-05-31'),
  updated_at = updated_at
WHERE slug = 'ayush-scholarship-scheme-2026-27-iccr-international';

UPDATE Article SET
  apply_start_date = COALESCE(apply_start_date, '2026-06-01'),
  apply_last_date = COALESCE(apply_last_date, '2026-10-31'),
  updated_at = updated_at
WHERE slug = 'beedi-cine-mine-workers-scholarship-2026-27';

UPDATE Article SET
  qualification = COALESCE(qualification, 'BSEB Class 10 pass in 2026'),
  location = COALESCE(location, 'Bihar'),
  apply_start_date = COALESCE(apply_start_date, '2026-05-25'),
  updated_at = updated_at
WHERE slug = 'bihar-board-10th-pass-scholarship-2026';

UPDATE Article SET
  qualification = COALESCE(qualification, 'BSEB Class 12 pass in 2026 (unmarried girls)'),
  location = COALESCE(location, 'Bihar'),
  apply_start_date = COALESCE(apply_start_date, '2026-05-25'),
  updated_at = updated_at
WHERE slug = 'bihar-board-inter-pass-scholarship-2026';

UPDATE Article SET
  qualification = COALESCE(qualification, 'Any graduate'),
  location = COALESCE(location, 'Bihar'),
  updated_at = updated_at
WHERE slug = 'bihar-police-si-syllabus-exam-pattern-pet';

UPDATE Article SET
  total_posts = COALESCE(total_posts, 32388),
  qualification = COALESCE(qualification, 'Varies by class level'),
  location = COALESCE(location, 'Bihar'),
  apply_start_date = COALESCE(apply_start_date, '2026-09-21'),
  updated_at = updated_at
WHERE slug = 'bpsc-tre-4-2026-school-teacher-32388-posts';

UPDATE Article SET
  total_posts = COALESCE(total_posts, 3500),
  qualification = COALESCE(qualification, 'Any graduate'),
  location = COALESCE(location, 'All India'),
  apply_start_date = COALESCE(apply_start_date, '2026-10-01'),
  apply_last_date = COALESCE(apply_last_date, '2026-10-17'),
  updated_at = updated_at
WHERE slug = 'canara-bank-apprentice-recruitment-2026-3500-seats';

UPDATE Article SET
  qualification = COALESCE(qualification, 'Bachelor''s degree with 50% (45% SC/ST/PwD)'),
  apply_start_date = COALESCE(apply_start_date, '2026-08-03'),
  apply_last_date = COALESCE(apply_last_date, '2026-09-22'),
  key_dates = IF(COALESCE(JSON_LENGTH(key_dates), 0) = 0, CAST('[{"label": "Admit card", "date": "2026-11-04"}, {"label": "CAT exam", "date": "2026-11-29"}]' AS JSON), key_dates),
  updated_at = updated_at
WHERE slug = 'cat-2026-exam-date-admit-card-form-correction';

UPDATE Article SET
  qualification = COALESCE(qualification, 'UG: Class 12 pass; PG: LLB'),
  apply_start_date = COALESCE(apply_start_date, '2026-08-03'),
  apply_last_date = COALESCE(apply_last_date, '2026-10-31'),
  key_dates = IF(COALESCE(JSON_LENGTH(key_dates), 0) = 0, CAST('[{"label": "CLAT exam", "date": "2026-12-06"}]' AS JSON), key_dates),
  updated_at = updated_at
WHERE slug = 'clat-2027-registration-last-date-exam-date';

UPDATE Article SET
  total_posts = COALESCE(total_posts, 83),
  location = COALESCE(location, 'Bihar'),
  key_dates = IF(COALESCE(JSON_LENGTH(key_dates), 0) = 0, CAST('[{"label": "PST admit card", "date": "2026-09-05"}, {"label": "Duplicate admit card at CSBC office", "date": "2026-09-10"}, {"label": "Physical standard test (PST)", "date": "2026-09-12"}]' AS JSON), key_dates),
  updated_at = updated_at
WHERE slug = 'csbc-bihar-police-special-branch-constable-pst-admit-card-2026';

UPDATE Article SET
  key_dates = IF(COALESCE(JSON_LENGTH(key_dates), 0) = 0, CAST('[{"label": "CSEET exam begins", "date": "2026-10-01"}]' AS JSON), key_dates),
  updated_at = updated_at
WHERE slug = 'cseet-october-2026-admit-card';

UPDATE Article SET
  qualification = COALESCE(qualification, 'Master''s degree with 55% (50% reserved)'),
  apply_start_date = COALESCE(apply_start_date, '2026-10-07'),
  apply_last_date = COALESCE(apply_last_date, '2026-11-05'),
  key_dates = IF(COALESCE(JSON_LENGTH(key_dates), 0) = 0, CAST('[{"label": "Late-fee applications close", "date": "2026-11-09"}, {"label": "Correction window closes", "date": "2026-11-12"}, {"label": "Exam begins", "date": "2026-12-19"}, {"label": "Exam day 2", "date": "2026-12-22"}, {"label": "Exam day 3", "date": "2026-12-27"}]' AS JSON), key_dates),
  updated_at = updated_at
WHERE slug = 'csir-net-december-2026-syllabus-exam-pattern';

UPDATE Article SET
  apply_last_date = COALESCE(apply_last_date, '2026-09-01'),
  key_dates = IF(COALESCE(JSON_LENGTH(key_dates), 0) = 0, CAST('[{"label": "CTET exam begins", "date": "2026-12-12"}]' AS JSON), key_dates),
  updated_at = updated_at
WHERE slug = 'ctet-december-2026-syllabus-exam-pattern';

UPDATE Article SET
  total_posts = COALESCE(total_posts, 27),
  location = COALESCE(location, 'Delhi'),
  key_dates = IF(COALESCE(JSON_LENGTH(key_dates), 0) = 0, CAST('[{"label": "Mains admit card", "date": "2026-10-05"}, {"label": "Mains exam begins", "date": "2026-10-10"}]' AS JSON), key_dates),
  updated_at = updated_at
WHERE slug = 'delhi-hjs-mains-admit-card-2026';

UPDATE Article SET
  apply_start_date = COALESCE(apply_start_date, '2026-09-02'),
  apply_last_date = COALESCE(apply_last_date, '2026-09-27'),
  key_dates = IF(COALESCE(JSON_LENGTH(key_dates), 0) = 0, CAST('[{"label": "Late-fee registration closes", "date": "2026-10-05"}, {"label": "GATE exam begins", "date": "2027-02-06"}, {"label": "Result", "date": "2027-03-19"}]' AS JSON), key_dates),
  updated_at = updated_at
WHERE slug = 'gate-2027-syllabus-exam-pattern';

UPDATE Article SET
  total_posts = COALESCE(total_posts, 1265),
  location = COALESCE(location, 'Haryana'),
  key_dates = IF(COALESCE(JSON_LENGTH(key_dates), 0) = 0, CAST('[{"label": "Written exam begins", "date": "2026-08-24"}, {"label": "Objections close", "date": "2026-09-16"}]' AS JSON), key_dates),
  updated_at = updated_at
WHERE slug = 'haryana-courts-clerk-answer-key-2026';

UPDATE Article SET
  location = COALESCE(location, 'Haryana'),
  updated_at = updated_at
WHERE slug = 'haryana-post-matric-pre-matric-scholarship-pendency-deadline-10-june-2026';

UPDATE Article SET
  qualification = COALESCE(qualification, 'BE with 60% marks'),
  location = COALESCE(location, 'Nepal'),
  apply_last_date = COALESCE(apply_last_date, '2026-06-04'),
  updated_at = updated_at
WHERE slug = 'hjbss-2026-27';

UPDATE Article SET
  qualification = COALESCE(qualification, 'Any graduate'),
  key_dates = IF(COALESCE(JSON_LENGTH(key_dates), 0) = 0, CAST('[{"label": "Prelims exam begins (tentative)", "date": "2026-10-10"}, {"label": "Main exam (tentative)", "date": "2026-12-27"}]' AS JSON), key_dates),
  updated_at = updated_at
WHERE slug = 'ibps-clerk-csa-xvi-2026-exam-date-notification';

UPDATE Article SET
  key_dates = IF(COALESCE(JSON_LENGTH(key_dates), 0) = 0, CAST('[{"label": "Prelims call letter", "date": "2026-10-01"}, {"label": "Prelims exam begins", "date": "2026-10-10"}, {"label": "Main exam", "date": "2026-12-27"}]' AS JSON), key_dates),
  updated_at = updated_at
WHERE slug = 'ibps-clerk-prelims-admit-card-2026';

UPDATE Article SET
  total_posts = COALESCE(total_posts, 7565),
  key_dates = IF(COALESCE(JSON_LENGTH(key_dates), 0) = 0, CAST('[{"label": "Main exam", "date": "2026-10-04"}]' AS JSON), key_dates),
  updated_at = updated_at
WHERE slug = 'ibps-po-mains-admit-card-2026';

UPDATE Article SET
  total_posts = COALESCE(total_posts, 7565),
  key_dates = IF(COALESCE(JSON_LENGTH(key_dates), 0) = 0, CAST('[{"label": "Main exam call letter", "date": "2026-09-24"}, {"label": "Main exam", "date": "2026-10-04"}]' AS JSON), key_dates),
  updated_at = updated_at
WHERE slug = 'ibps-po-mains-admit-card-2026-out';

UPDATE Article SET
  total_posts = COALESCE(total_posts, 7565),
  key_dates = IF(COALESCE(JSON_LENGTH(key_dates), 0) = 0, CAST('[{"label": "Prelims exam begins", "date": "2026-08-22"}, {"label": "Prelims result", "date": "2026-09-23"}, {"label": "Main exam", "date": "2026-10-04"}]' AS JSON), key_dates),
  updated_at = updated_at
WHERE slug = 'ibps-po-prelims-result-2026';

UPDATE Article SET
  total_posts = COALESCE(total_posts, 13745),
  qualification = COALESCE(qualification, 'Any graduate (Scale II/III need experience)'),
  apply_start_date = COALESCE(apply_start_date, '2026-09-01'),
  apply_last_date = COALESCE(apply_last_date, '2026-09-21'),
  key_dates = IF(COALESCE(JSON_LENGTH(key_dates), 0) = 0, CAST('[{"label": "Officer Scale I prelims begin", "date": "2026-11-21"}, {"label": "Office Assistant prelims begin", "date": "2026-12-06"}, {"label": "Officer mains and single exam", "date": "2026-12-20"}, {"label": "Office Assistant mains", "date": "2027-01-30"}]' AS JSON), key_dates),
  updated_at = updated_at
WHERE slug = 'ibps-rrb-crp-xv-2026-last-date';

UPDATE Article SET
  location = COALESCE(location, 'Kyrgyzstan'),
  apply_last_date = COALESCE(apply_last_date, '2026-05-31'),
  updated_at = updated_at
WHERE slug = 'iccr-scholarship-2026-27-last-date-extended-bishkek';

UPDATE Article SET
  location = COALESCE(location, 'Nepal'),
  apply_start_date = COALESCE(apply_start_date, '2026-02-27'),
  apply_last_date = COALESCE(apply_last_date, '2026-04-15'),
  updated_at = updated_at
WHERE slug = 'iccr-scholarship-nepal-2026-27';

UPDATE Article SET
  qualification = COALESCE(qualification, 'Bachelor''s degree or final year'),
  apply_start_date = COALESCE(apply_start_date, '2026-09-11'),
  apply_last_date = COALESCE(apply_last_date, '2026-10-19'),
  key_dates = IF(COALESCE(JSON_LENGTH(key_dates), 0) = 0, CAST('[{"label": "JAM exam", "date": "2027-02-14"}, {"label": "Result", "date": "2027-03-18"}]' AS JSON), key_dates),
  updated_at = updated_at
WHERE slug = 'iit-jam-2027-registration-last-date-extended';

UPDATE Article SET
  qualification = COALESCE(qualification, 'Bachelor''s/Master''s with 7.0/10 CGPA or first class'),
  location = COALESCE(location, 'IIT Madras'),
  updated_at = updated_at
WHERE slug = 'iit-madras-international-students-admission-2026';

UPDATE Article SET
  key_dates = IF(COALESCE(JSON_LENGTH(key_dates), 0) = 0, CAST('[{"label": "Tax audit report due", "date": "2026-09-30"}, {"label": "Audit-case ITR due", "date": "2026-10-31"}, {"label": "Transfer pricing ITR due", "date": "2026-11-30"}, {"label": "Belated ITR due", "date": "2026-12-31"}, {"label": "Revised ITR due", "date": "2027-03-31"}]' AS JSON), key_dates),
  updated_at = updated_at
WHERE slug = 'income-tax-e-filing-portal-incometax-gov-in-guide-2026';

UPDATE Article SET
  qualification = COALESCE(qualification, 'First-year UG student (regular)'),
  location = COALESCE(location, 'North Eastern Region'),
  apply_start_date = COALESCE(apply_start_date, '2026-09-16'),
  apply_last_date = COALESCE(apply_last_date, '2026-10-31'),
  updated_at = updated_at
WHERE slug = 'ishan-uday-scholarship-2026-27';

UPDATE Article SET
  total_posts = COALESCE(total_posts, 267),
  key_dates = IF(COALESCE(JSON_LENGTH(key_dates), 0) = 0, CAST('[{"label": "Written test", "date": "2026-09-21"}, {"label": "Answer key", "date": "2026-09-25"}, {"label": "Objections close", "date": "2026-09-28"}]' AS JSON), key_dates),
  updated_at = updated_at
WHERE slug = 'isro-assistant-udc-jpa-steno-answer-key-2026';

UPDATE Article SET
  qualification = COALESCE(qualification, 'ITI trainees'),
  location = COALESCE(location, 'Haryana'),
  updated_at = updated_at
WHERE slug = 'iti-haryana-scholarship-2026';

UPDATE Article SET
  qualification = COALESCE(qualification, 'Class 12 passed in 2025/2026 or appearing in 2027'),
  key_dates = IF(COALESCE(JSON_LENGTH(key_dates), 0) = 0, CAST('[{"label": "Session 1 exam begins (tentative)", "date": "2027-01-22"}]' AS JSON), key_dates),
  updated_at = updated_at
WHERE slug = 'jee-main-2027-session-1-exam-dates-registration';

UPDATE Article SET
  location = COALESCE(location, 'Jharkhand'),
  updated_at = updated_at
WHERE slug = 'jharkhand-ekalyan-pre-post-matric-scholarship-2026-27-registration-open';

UPDATE Article SET
  qualification = COALESCE(qualification, 'PUC equivalent, Diploma or ITI student'),
  location = COALESCE(location, 'Karnataka'),
  apply_last_date = COALESCE(apply_last_date, '2026-06-15'),
  key_dates = IF(COALESCE(JSON_LENGTH(key_dates), 0) = 0, CAST('[{"label": "Selected students list", "date": "2026-06-19"}]' AS JSON), key_dates),
  updated_at = updated_at
WHERE slug = 'karnataka-post-matric-hostel-admission-2026-27';

UPDATE Article SET
  location = COALESCE(location, 'Karnataka'),
  apply_last_date = COALESCE(apply_last_date, '2026-06-08'),
  updated_at = updated_at
WHERE slug = 'karnataka-pre-matric-hostel-admission-2026-27';

UPDATE Article SET
  total_posts = COALESCE(total_posts, 869),
  qualification = COALESCE(qualification, 'Varies by post'),
  location = COALESCE(location, 'Karnataka'),
  apply_start_date = COALESCE(apply_start_date, '2026-09-19'),
  apply_last_date = COALESCE(apply_last_date, '2026-10-15'),
  key_dates = IF(COALESCE(JSON_LENGTH(key_dates), 0) = 0, CAST('[{"label": "Fee payment closes", "date": "2026-10-16"}, {"label": "Written exam", "date": "2026-11-21"}]' AS JSON), key_dates),
  updated_at = updated_at
WHERE slug = 'karnataka-prisons-recruitment-2026-869-jailor-warder-posts';

UPDATE Article SET
  location = COALESCE(location, 'Karnataka'),
  key_dates = IF(COALESCE(JSON_LENGTH(key_dates), 0) = 0, CAST('[{"label": "Ration card e-KYC deadline", "date": "2026-10-20"}]' AS JSON), key_dates),
  updated_at = updated_at
WHERE slug = 'karnataka-ration-card-ekyc-deadline-20-october-2026';

UPDATE Article SET
  location = COALESCE(location, 'Karnataka'),
  apply_last_date = COALESCE(apply_last_date, '2026-06-10'),
  updated_at = updated_at
WHERE slug = 'karnataka-ssp-arya-vaisya-post-matric-scholarship-2026';

UPDATE Article SET
  location = COALESCE(location, 'Kerala'),
  key_dates = IF(COALESCE(JSON_LENGTH(key_dates), 0) = 0, CAST('[{"label": "Objections close", "date": "2026-10-16"}, {"label": "Objections close (Motor Mechanic)", "date": "2026-10-17"}]' AS JSON), key_dates),
  updated_at = updated_at
WHERE slug = 'kerala-psc-answer-key-october-2026';

UPDATE Article SET
  location = COALESCE(location, 'Kerala'),
  apply_start_date = COALESCE(apply_start_date, '2026-04-22'),
  apply_last_date = COALESCE(apply_last_date, '2026-05-16'),
  key_dates = IF(COALESCE(JSON_LENGTH(key_dates), 0) = 0, CAST('[{"label": "Printout due at institution", "date": "2026-05-23"}]' AS JSON), key_dates),
  updated_at = updated_at
WHERE slug = 'kshec-scholarship-renewal-2025-26';

UPDATE Article SET
  qualification = COALESCE(qualification, 'Class 12 (or Class 10) with 60% marks'),
  apply_last_date = COALESCE(apply_last_date, '2026-09-30'),
  updated_at = updated_at
WHERE slug = 'lic-golden-jubilee-scholarship-2026';

UPDATE Article SET
  location = COALESCE(location, 'Maharashtra'),
  updated_at = updated_at
WHERE slug = 'mahadbt-20-portal-migration-june-2026';

UPDATE Article SET
  total_posts = COALESCE(total_posts, 10),
  qualification = COALESCE(qualification, 'B.Sc. or BE/B.Tech with 50% marks'),
  location = COALESCE(location, 'Dehradun'),
  apply_last_date = COALESCE(apply_last_date, '2026-05-25'),
  updated_at = updated_at
WHERE slug = 'mea-fri-scholarship-2026-bimstec-msc-forestry';

UPDATE Article SET
  location = COALESCE(location, 'Meghalaya'),
  updated_at = updated_at
WHERE slug = 'meghalaya-hfw-ripans-stipend-book-grant-2026';

UPDATE Article SET
  total_posts = COALESCE(total_posts, 7500),
  qualification = COALESCE(qualification, '10th pass'),
  location = COALESCE(location, 'Madhya Pradesh'),
  apply_start_date = COALESCE(apply_start_date, '2026-09-22'),
  apply_last_date = COALESCE(apply_last_date, '2026-10-06'),
  key_dates = IF(COALESCE(JSON_LENGTH(key_dates), 0) = 0, CAST('[{"label": "Correction window closes", "date": "2026-10-11"}, {"label": "Written exam begins (provisional)", "date": "2026-11-19"}]' AS JSON), key_dates),
  updated_at = updated_at
WHERE slug = 'mp-police-constable-recruitment-2026-mpesb';

UPDATE Article SET
  qualification = COALESCE(qualification, 'B.Sc. (Agriculture) with 60% marks'),
  location = COALESCE(location, 'Nepal'),
  apply_last_date = COALESCE(apply_last_date, '2026-05-29'),
  updated_at = updated_at
WHERE slug = 'naf-msc-agriculture-scholarship-2026-27';

UPDATE Article SET
  qualification = COALESCE(qualification, 'Bachelor''s or Master''s degree with 60% marks'),
  updated_at = updated_at
WHERE slug = 'national-overseas-scholarship-sc-2026-27';

UPDATE Article SET
  apply_start_date = COALESCE(apply_start_date, '2026-06-01'),
  apply_last_date = COALESCE(apply_last_date, '2026-10-31'),
  updated_at = updated_at
WHERE slug = 'national-scholarship-portal-scholarships-gov-in-guide-2026-27';

UPDATE Article SET
  last_date_tentative = IF(apply_last_date IS NULL, TRUE, last_date_tentative),
  qualification = COALESCE(qualification, 'NEET PG 2026 qualified'),
  apply_start_date = COALESCE(apply_start_date, '2026-10-12'),
  apply_last_date = COALESCE(apply_last_date, '2026-10-21'),
  key_dates = IF(COALESCE(JSON_LENGTH(key_dates), 0) = 0, CAST('[{"label": "Round 1 result (tentative)", "date": "2026-10-24"}, {"label": "Round 2 registration closes (tentative)", "date": "2026-11-11"}, {"label": "Round 2 result (tentative)", "date": "2026-11-14"}, {"label": "Round 3 registration closes (tentative)", "date": "2026-12-01"}, {"label": "Stray round closes (tentative)", "date": "2026-12-21"}, {"label": "Stray round result (tentative)", "date": "2026-12-24"}]' AS JSON), key_dates),
  updated_at = updated_at
WHERE slug = 'neet-pg-counselling-2026-schedule-round-1';

UPDATE Article SET
  key_dates = IF(COALESCE(JSON_LENGTH(key_dates), 0) = 0, CAST('[{"label": "NEET PG exam", "date": "2026-08-30"}, {"label": "Result", "date": "2026-09-24"}, {"label": "Scorecards available from", "date": "2026-10-01"}]' AS JSON), key_dates),
  updated_at = updated_at
WHERE slug = 'neet-pg-result-2026-cut-off-scorecard';

UPDATE Article SET
  qualification = COALESCE(qualification, 'NEET UG 2026 qualified'),
  apply_start_date = COALESCE(apply_start_date, '2026-09-22'),
  apply_last_date = COALESCE(apply_last_date, '2026-09-27'),
  key_dates = IF(COALESCE(JSON_LENGTH(key_dates), 0) = 0, CAST('[{"label": "Round 3 result", "date": "2026-09-30"}, {"label": "Stray round registration closes", "date": "2026-10-14"}, {"label": "Stray round result", "date": "2026-10-17"}]' AS JSON), key_dates),
  updated_at = updated_at
WHERE slug = 'neet-ug-counselling-2026-round-3-mcc';

UPDATE Article SET
  key_dates = IF(COALESCE(JSON_LENGTH(key_dates), 0) = 0, CAST('[{"label": "Free email update in app ends", "date": "2026-12-31"}, {"label": "Free document update ends", "date": "2027-06-14"}]' AS JSON), key_dates),
  updated_at = updated_at
WHERE slug = 'new-aadhaar-app-guide-2026-uidai';

UPDATE Article SET
  qualification = COALESCE(qualification, '55% in Class 7 (5% relaxation SC/ST)'),
  apply_start_date = COALESCE(apply_start_date, '2026-06-01'),
  apply_last_date = COALESCE(apply_last_date, '2026-10-31'),
  updated_at = updated_at
WHERE slug = 'nmms-scholarship-2026-27-last-date';

UPDATE Article SET
  apply_start_date = COALESCE(apply_start_date, '2026-06-01'),
  apply_last_date = COALESCE(apply_last_date, '2026-10-31'),
  key_dates = IF(COALESCE(JSON_LENGTH(key_dates), 0) = 0, CAST('[{"label": "Pre-matric applications close", "date": "2026-09-30"}]' AS JSON), key_dates),
  updated_at = updated_at
WHERE slug = 'nsp-scholarship-last-date-2026-27';

UPDATE Article SET
  apply_start_date = COALESCE(apply_start_date, '2026-06-01'),
  updated_at = updated_at
WHERE slug = 'nsp-scholarship-portal-2026-27';

UPDATE Article SET
  qualification = COALESCE(qualification, 'Studying in Class 8 in 2026-27'),
  apply_last_date = COALESCE(apply_last_date, '2026-10-15'),
  key_dates = IF(COALESCE(JSON_LENGTH(key_dates), 0) = 0, CAST('[{"label": "Lateral entry selection test", "date": "2027-04-10"}]' AS JSON), key_dates),
  updated_at = updated_at
WHERE slug = 'nvs-class-9-admission-2027-lateral-entry';

UPDATE Article SET
  location = COALESCE(location, 'Odisha'),
  apply_last_date = COALESCE(apply_last_date, '2026-06-30'),
  updated_at = updated_at
WHERE slug = 'odisha-cultural-grant-scheme-deadline-extension-2026';

UPDATE Article SET
  location = COALESCE(location, 'Odisha'),
  key_dates = IF(COALESCE(JSON_LENGTH(key_dates), 0) = 0, CAST('[{"label": "OSSTET exam", "date": "2026-09-30"}, {"label": "Answer key", "date": "2026-10-10"}]' AS JSON), key_dates),
  updated_at = updated_at
WHERE slug = 'osstet-2026-answer-key-scoring-key';

UPDATE Article SET
  total_posts = COALESCE(total_posts, 68),
  location = COALESCE(location, 'Patna High Court'),
  key_dates = IF(COALESCE(JSON_LENGTH(key_dates), 0) = 0, CAST('[{"label": "Preliminary test", "date": "2026-09-18"}, {"label": "Answer key", "date": "2026-09-24"}, {"label": "Objections close", "date": "2026-10-01"}]' AS JSON), key_dates),
  updated_at = updated_at
WHERE slug = 'patna-high-court-assistant-answer-key-2026';

UPDATE Article SET
  total_posts = COALESCE(total_posts, 30),
  key_dates = IF(COALESCE(JSON_LENGTH(key_dates), 0) = 0, CAST('[{"label": "Phase I call letter", "date": "2026-10-08"}, {"label": "Phase I exam", "date": "2026-10-15"}, {"label": "Phase II exam", "date": "2026-11-20"}]' AS JSON), key_dates),
  updated_at = updated_at
WHERE slug = 'pfrda-grade-a-admit-card-2026';

UPDATE Article SET
  qualification = COALESCE(qualification, '10th pass to postgraduate'),
  updated_at = updated_at
WHERE slug = 'pm-internship-scheme-pmis-2026-aicte';

UPDATE Article SET
  qualification = COALESCE(qualification, '60% in Class 12 or graduation'),
  apply_start_date = COALESCE(apply_start_date, '2026-08-01'),
  updated_at = updated_at
WHERE slug = 'pm-scholarship-scheme-pmss-2026-27-ex-servicemen-wards';

UPDATE Article SET
  qualification = COALESCE(qualification, 'College student at a listed top institution'),
  apply_start_date = COALESCE(apply_start_date, '2026-06-01'),
  apply_last_date = COALESCE(apply_last_date, '2026-10-31'),
  updated_at = updated_at
WHERE slug = 'pm-yasasvi-top-class-college-scholarship-2026-27';

UPDATE Article SET
  qualification = COALESCE(qualification, '12 years of schooling'),
  location = COALESCE(location, 'Agra'),
  apply_last_date = COALESCE(apply_last_date, '2026-05-25'),
  updated_at = updated_at
WHERE slug = 'propagation-of-hindi-abroad-scholarship-2026-27';

UPDATE Article SET
  location = COALESCE(location, 'Kolkata'),
  apply_start_date = COALESCE(apply_start_date, '2026-10-05'),
  apply_last_date = COALESCE(apply_last_date, '2026-11-16'),
  key_dates = IF(COALESCE(JSON_LENGTH(key_dates), 0) = 0, CAST('[{"label": "Pre-bid meeting", "date": "2026-11-02"}, {"label": "Technical bid opening", "date": "2026-11-17"}]' AS JSON), key_dates),
  updated_at = updated_at
WHERE slug = 'rbi-kolkata-als-ambulance-tender-2026';

UPDATE Article SET
  location = COALESCE(location, 'Mumbai'),
  apply_start_date = COALESCE(apply_start_date, '2026-10-13'),
  apply_last_date = COALESCE(apply_last_date, '2026-11-23'),
  key_dates = IF(COALESCE(JSON_LENGTH(key_dates), 0) = 0, CAST('[{"label": "Pre-bid meeting", "date": "2026-10-27"}, {"label": "Technical bid opening", "date": "2026-11-24"}]' AS JSON), key_dates),
  updated_at = updated_at
WHERE slug = 'rbi-mumbai-facility-management-tender-2026';

UPDATE Article SET
  apply_start_date = COALESCE(apply_start_date, '2026-10-07'),
  apply_last_date = COALESCE(apply_last_date, '2026-11-06'),
  key_dates = IF(COALESCE(JSON_LENGTH(key_dates), 0) = 0, CAST('[{"label": "Bid opening", "date": "2026-11-09"}]' AS JSON), key_dates),
  updated_at = updated_at
WHERE slug = 'rbi-social-media-management-agency-tender-2026';

UPDATE Article SET
  qualification = COALESCE(qualification, 'Studying in or passed Class 7'),
  location = COALESCE(location, 'Dehradun'),
  apply_start_date = COALESCE(apply_start_date, '2026-09-01'),
  apply_last_date = COALESCE(apply_last_date, '2026-09-30'),
  key_dates = IF(COALESCE(JSON_LENGTH(key_dates), 0) = 0, CAST('[{"label": "Late-fee applications close", "date": "2026-10-07"}, {"label": "Correction window closes", "date": "2026-10-11"}, {"label": "Stage-I written exam", "date": "2026-12-06"}]' AS JSON), key_dates),
  updated_at = updated_at
WHERE slug = 'rimcee-2026-correction-window-rimc-admission';

UPDATE Article SET
  apply_start_date = COALESCE(apply_start_date, '2026-09-23'),
  apply_last_date = COALESCE(apply_last_date, '2026-10-20'),
  key_dates = IF(COALESCE(JSON_LENGTH(key_dates), 0) = 0, CAST('[{"label": "Late-fee applications close", "date": "2026-10-25"}, {"label": "Entrance exam", "date": "2026-12-13"}]' AS JSON), key_dates),
  updated_at = updated_at
WHERE slug = 'rms-cet-2026-rashtriya-military-school-admission';

UPDATE Article SET
  key_dates = IF(COALESCE(JSON_LENGTH(key_dates), 0) = 0, CAST('[{"label": "CBT-2 exam", "date": "2026-07-28"}]' AS JSON), key_dates),
  updated_at = updated_at
WHERE slug = 'rrb-alp-cbt-2-result-2026-cen-01-2025';

UPDATE Article SET
  total_posts = COALESCE(total_posts, 22195),
  key_dates = IF(COALESCE(JSON_LENGTH(key_dates), 0) = 0, CAST('[{"label": "CBT begins", "date": "2026-08-03"}]' AS JSON), key_dates),
  updated_at = updated_at
WHERE slug = 'rrb-group-d-result-2026-cen-09-2025';

UPDATE Article SET
  key_dates = IF(COALESCE(JSON_LENGTH(key_dates), 0) = 0, CAST('[{"label": "CBT-2 exam", "date": "2026-07-02"}, {"label": "CBT-2 result", "date": "2026-09-16"}]' AS JSON), key_dates),
  updated_at = updated_at
WHERE slug = 'rrb-je-cbt-2-result-2026-cen-05-2025';

UPDATE Article SET
  key_dates = IF(COALESCE(JSON_LENGTH(key_dates), 0) = 0, CAST('[{"label": "CBT-1 begins", "date": "2026-10-27"}]' AS JSON), key_dates),
  updated_at = updated_at
WHERE slug = 'rrb-je-syllabus-2026-cbt-1-exam-pattern-cen-04-2026';

UPDATE Article SET
  last_date_tentative = IF(apply_last_date IS NULL, TRUE, last_date_tentative),
  total_posts = COALESCE(total_posts, 5165),
  qualification = COALESCE(qualification, 'Graduate or 12th pass, by post'),
  apply_start_date = COALESCE(apply_start_date, '2026-10-08'),
  apply_last_date = COALESCE(apply_last_date, '2026-11-13'),
  key_dates = IF(COALESCE(JSON_LENGTH(key_dates), 0) = 0, CAST('[{"label": "Graduate posts close (tentative)", "date": "2026-11-06"}]' AS JSON), key_dates),
  updated_at = updated_at
WHERE slug = 'rrb-ntpc-recruitment-2026-5165-posts-cen-06-07-2026';

UPDATE Article SET
  total_posts = COALESCE(total_posts, 3058),
  key_dates = IF(COALESCE(JSON_LENGTH(key_dates), 0) = 0, CAST('[{"label": "CBT-2 exam", "date": "2026-09-17"}]' AS JSON), key_dates),
  updated_at = updated_at
WHERE slug = 'rrb-ntpc-ug-cbt-2-answer-key-2026-cen-07-2025';

UPDATE Article SET
  total_posts = COALESCE(total_posts, 590),
  qualification = COALESCE(qualification, 'Varies by post'),
  apply_start_date = COALESCE(apply_start_date, '2026-09-15'),
  apply_last_date = COALESCE(apply_last_date, '2026-10-14'),
  key_dates = IF(COALESCE(JSON_LENGTH(key_dates), 0) = 0, CAST('[{"label": "Fee payment closes", "date": "2026-10-16"}, {"label": "Correction window closes", "date": "2026-10-26"}]' AS JSON), key_dates),
  updated_at = updated_at
WHERE slug = 'rrb-paramedical-recruitment-2026-cen-05-2026';

UPDATE Article SET
  key_dates = IF(COALESCE(JSON_LENGTH(key_dates), 0) = 0, CAST('[{"label": "CBT begins (tentative)", "date": "2026-10-12"}]' AS JSON), key_dates),
  updated_at = updated_at
WHERE slug = 'rrb-section-controller-exam-date-2026-cen-03-2026';

UPDATE Article SET
  total_posts = COALESCE(total_posts, 6557),
  key_dates = IF(COALESCE(JSON_LENGTH(key_dates), 0) = 0, CAST('[{"label": "CBT-1 begins", "date": "2026-10-06"}]' AS JSON), key_dates),
  updated_at = updated_at
WHERE slug = 'rrb-technician-admit-card-2026-cen-02-2026';

UPDATE Article SET
  last_date_tentative = IF(apply_last_date IS NULL, TRUE, last_date_tentative),
  total_posts = COALESCE(total_posts, 2008),
  qualification = COALESCE(qualification, '10th pass (50%) with ITI'),
  location = COALESCE(location, 'North Western Railway, Jaipur'),
  apply_last_date = COALESCE(apply_last_date, '2026-11-06'),
  updated_at = updated_at
WHERE slug = 'rrc-nwr-apprentice-recruitment-2026-2008-posts';

UPDATE Article SET
  qualification = COALESCE(qualification, 'Class 12 with 60% marks'),
  location = COALESCE(location, 'Nepal'),
  apply_last_date = COALESCE(apply_last_date, '2026-05-21'),
  updated_at = updated_at
WHERE slug = 'saarc-scholarship-bsc-hospitality-hotel-management-2026-27';

UPDATE Article SET
  location = COALESCE(location, 'Amaravati, Andhra Pradesh'),
  apply_last_date = COALESCE(apply_last_date, '2026-10-22'),
  key_dates = IF(COALESCE(JSON_LENGTH(key_dates), 0) = 0, CAST('[{"label": "Pre-bid meeting", "date": "2026-10-13"}]' AS JSON), key_dates),
  updated_at = updated_at
WHERE slug = 'sbi-amaravati-apmcf-tender-2026-residential-quarters';

UPDATE Article SET
  location = COALESCE(location, 'Mumbai'),
  apply_last_date = COALESCE(apply_last_date, '2026-10-19'),
  key_dates = IF(COALESCE(JSON_LENGTH(key_dates), 0) = 0, CAST('[{"label": "Pre-bid meeting", "date": "2026-10-03"}]' AS JSON), key_dates),
  updated_at = updated_at
WHERE slug = 'sbi-consultant-rfp-benchmark-rates-pos-qr-soundbox-2026';

UPDATE Article SET
  location = COALESCE(location, 'Maharashtra'),
  apply_last_date = COALESCE(apply_last_date, '2026-11-12'),
  updated_at = updated_at
WHERE slug = 'sbi-maharashtra-circle-empanelment-2026';

UPDATE Article SET
  key_dates = IF(COALESCE(JSON_LENGTH(key_dates), 0) = 0, CAST('[{"label": "Karnataka voter roll objections close", "date": "2026-09-23"}]' AS JSON), key_dates),
  updated_at = updated_at
WHERE slug = 'sir-phase-3-voter-list-2026-check-name';

UPDATE Article SET
  total_posts = COALESCE(total_posts, 23),
  updated_at = updated_at
WHERE slug = 'spmcil-admit-card-2026-cbt-postponed';

UPDATE Article SET
  total_posts = COALESCE(total_posts, 12256),
  key_dates = IF(COALESCE(JSON_LENGTH(key_dates), 0) = 0, CAST('[{"label": "Tier 1 begins", "date": "2026-09-30"}]' AS JSON), key_dates),
  updated_at = updated_at
WHERE slug = 'ssc-cgl-2026-tier-1-admit-card-city-slip';

UPDATE Article SET
  total_posts = COALESCE(total_posts, 2536),
  qualification = COALESCE(qualification, '12th pass'),
  apply_start_date = COALESCE(apply_start_date, '2026-09-07'),
  apply_last_date = COALESCE(apply_last_date, '2026-10-07'),
  key_dates = IF(COALESCE(JSON_LENGTH(key_dates), 0) = 0, CAST('[{"label": "Fee payment closes", "date": "2026-10-08"}, {"label": "Correction window closes", "date": "2026-10-16"}]' AS JSON), key_dates),
  updated_at = updated_at
WHERE slug = 'ssc-chsl-2026-notification-apply-online';

UPDATE Article SET
  total_posts = COALESCE(total_posts, 2536),
  qualification = COALESCE(qualification, '12th pass'),
  apply_last_date = COALESCE(apply_last_date, '2026-10-07'),
  key_dates = IF(COALESCE(JSON_LENGTH(key_dates), 0) = 0, CAST('[{"label": "Fee payment closes", "date": "2026-10-08"}, {"label": "Correction window closes", "date": "2026-10-16"}]' AS JSON), key_dates),
  updated_at = updated_at
WHERE slug = 'ssc-chsl-syllabus-2026-tier-1-tier-2-exam-pattern';

UPDATE Article SET
  total_posts = COALESCE(total_posts, 1871),
  apply_last_date = COALESCE(apply_last_date, '2026-09-30'),
  key_dates = IF(COALESCE(JSON_LENGTH(key_dates), 0) = 0, CAST('[{"label": "Fee payment closes", "date": "2026-10-01"}, {"label": "Correction window closes", "date": "2026-10-10"}, {"label": "Paper-I begins (proposed)", "date": "2026-11-20"}]' AS JSON), key_dates),
  updated_at = updated_at
WHERE slug = 'ssc-cpo-2026-syllabus-exam-pattern';

UPDATE Article SET
  total_posts = COALESCE(total_posts, 1871),
  qualification = COALESCE(qualification, 'Any graduate (SI Fire: science or diploma)'),
  apply_start_date = COALESCE(apply_start_date, '2026-09-10'),
  apply_last_date = COALESCE(apply_last_date, '2026-09-30'),
  key_dates = IF(COALESCE(JSON_LENGTH(key_dates), 0) = 0, CAST('[{"label": "Fee payment closes", "date": "2026-10-01"}, {"label": "Correction window closes", "date": "2026-10-10"}]' AS JSON), key_dates),
  updated_at = updated_at
WHERE slug = 'ssc-cpo-si-delhi-police-capf-2026-notification';

UPDATE Article SET
  key_dates = IF(COALESCE(JSON_LENGTH(key_dates), 0) = 0, CAST('[{"label": "JE Paper-I begins (proposed)", "date": "2026-11-02"}, {"label": "CPO (SI) exam begins (proposed)", "date": "2026-11-20"}, {"label": "CHSL Tier-I begins (proposed)", "date": "2026-11-30"}]' AS JSON), key_dates),
  updated_at = updated_at
WHERE slug = 'ssc-exam-schedule-je-cpo-chsl-2026';

UPDATE Article SET
  qualification = COALESCE(qualification, '10th pass'),
  updated_at = updated_at
WHERE slug = 'ssc-gd-constable-2027-notification-expected-date';

UPDATE Article SET
  qualification = COALESCE(qualification, '10th pass'),
  updated_at = updated_at
WHERE slug = 'ssc-gd-constable-2027-syllabus-exam-pattern';

UPDATE Article SET
  key_dates = IF(COALESCE(JSON_LENGTH(key_dates), 0) = 0, CAST('[{"label": "CBE begins", "date": "2026-04-27"}, {"label": "CBE result", "date": "2026-10-12"}]' AS JSON), key_dates),
  updated_at = updated_at
WHERE slug = 'ssc-gd-constable-result-2026-pet-pst';

UPDATE Article SET
  total_posts = COALESCE(total_posts, 1748),
  apply_start_date = COALESCE(apply_start_date, '2026-09-02'),
  apply_last_date = COALESCE(apply_last_date, '2026-09-22'),
  key_dates = IF(COALESCE(JSON_LENGTH(key_dates), 0) = 0, CAST('[{"label": "Fee payment closes", "date": "2026-09-23"}, {"label": "Correction window closes", "date": "2026-09-30"}, {"label": "Paper-I begins (proposed)", "date": "2026-11-02"}]' AS JSON), key_dates),
  updated_at = updated_at
WHERE slug = 'ssc-je-2026-syllabus-exam-pattern';

UPDATE Article SET
  total_posts = COALESCE(total_posts, 303),
  key_dates = IF(COALESCE(JSON_LENGTH(key_dates), 0) = 0, CAST('[{"label": "Answer key", "date": "2026-09-21"}, {"label": "Objections close", "date": "2026-09-24"}]' AS JSON), key_dates),
  updated_at = updated_at
WHERE slug = 'ssc-jht-answer-key-2026';

UPDATE Article SET
  qualification = COALESCE(qualification, '10th, 12th or graduate, by post'),
  key_dates = IF(COALESCE(JSON_LENGTH(key_dates), 0) = 0, CAST('[{"label": "Exam begins", "date": "2026-09-16"}, {"label": "Answer key", "date": "2026-10-09"}, {"label": "Objections close", "date": "2026-10-12"}]' AS JSON), key_dates),
  updated_at = updated_at
WHERE slug = 'ssc-selection-post-phase-14-answer-key-2026';

UPDATE Article SET
  total_posts = COALESCE(total_posts, 1170),
  key_dates = IF(COALESCE(JSON_LENGTH(key_dates), 0) = 0, CAST('[{"label": "Exam begins", "date": "2026-09-09"}]' AS JSON), key_dates),
  updated_at = updated_at
WHERE slug = 'ssc-stenographer-answer-key-2026';

UPDATE Article SET
  total_posts = COALESCE(total_posts, 20),
  qualification = COALESCE(qualification, 'Graduate with shorthand and experience'),
  apply_start_date = COALESCE(apply_start_date, '2026-10-25'),
  apply_last_date = COALESCE(apply_last_date, '2026-11-15'),
  key_dates = IF(COALESCE(JSON_LENGTH(key_dates), 0) = 0, CAST('[{"label": "Objective test (tentative)", "date": "2026-12-07"}, {"label": "Answer key (tentative)", "date": "2026-12-08"}, {"label": "Objections close (tentative)", "date": "2026-12-09"}]' AS JSON), key_dates),
  updated_at = updated_at
WHERE slug = 'supreme-court-court-master-shorthand-recruitment-2026';

UPDATE Article SET
  qualification = COALESCE(qualification, 'Class 12 passed in 2026 or appearing in 2027'),
  apply_start_date = COALESCE(apply_start_date, '2026-10-01'),
  apply_last_date = COALESCE(apply_last_date, '2026-10-31'),
  key_dates = IF(COALESCE(JSON_LENGTH(key_dates), 0) = 0, CAST('[{"label": "Late-fee registration closes", "date": "2026-11-06"}, {"label": "Admit card", "date": "2027-01-01"}, {"label": "UCEED exam", "date": "2027-01-17"}, {"label": "Answer key objections close", "date": "2027-01-21"}, {"label": "Result", "date": "2027-03-06"}]' AS JSON), key_dates),
  updated_at = updated_at
WHERE slug = 'uceed-2027-registration-bdes-admission';

UPDATE Article SET
  last_date_tentative = IF(apply_last_date IS NULL, TRUE, last_date_tentative),
  qualification = COALESCE(qualification, 'Master''s degree with 55% (50% reserved)'),
  apply_start_date = COALESCE(apply_start_date, '2026-10-08'),
  apply_last_date = COALESCE(apply_last_date, '2026-10-28'),
  key_dates = IF(COALESCE(JSON_LENGTH(key_dates), 0) = 0, CAST('[{"label": "Late-fee applications close", "date": "2026-10-31"}, {"label": "Correction window closes", "date": "2026-11-04"}, {"label": "Exam begins (tentative)", "date": "2026-12-14"}]' AS JSON), key_dates),
  updated_at = updated_at
WHERE slug = 'ugc-net-december-2026-application-form';

UPDATE Article SET
  qualification = COALESCE(qualification, 'Master''s degree with 55% (50% reserved)'),
  key_dates = IF(COALESCE(JSON_LENGTH(key_dates), 0) = 0, CAST('[{"label": "Exam begins (tentative)", "date": "2026-12-14"}]' AS JSON), key_dates),
  updated_at = updated_at
WHERE slug = 'ugc-net-december-2026-syllabus-exam-pattern';

UPDATE Article SET
  key_dates = IF(COALESCE(JSON_LENGTH(key_dates), 0) = 0, CAST('[{"label": "Result (84 subjects)", "date": "2026-08-28"}, {"label": "Re-exam begins (3 subjects)", "date": "2026-09-09"}, {"label": "Re-exam result", "date": "2026-09-17"}]' AS JSON), key_dates),
  updated_at = updated_at
WHERE slug = 'ugc-net-june-2026-result';

UPDATE Article SET
  qualification = COALESCE(qualification, 'First-year regular PG student'),
  apply_start_date = COALESCE(apply_start_date, '2026-09-16'),
  apply_last_date = COALESCE(apply_last_date, '2026-10-31'),
  updated_at = updated_at
WHERE slug = 'ugc-nspg-scholarship-2026-27';

UPDATE Article SET
  total_posts = COALESCE(total_posts, 32679),
  location = COALESCE(location, 'Uttar Pradesh'),
  key_dates = IF(COALESCE(JSON_LENGTH(key_dates), 0) = 0, CAST('[{"label": "PET admit card", "date": "2026-09-24"}, {"label": "Physical test (PET) begins", "date": "2026-10-01"}]' AS JSON), key_dates),
  updated_at = updated_at
WHERE slug = 'up-police-constable-pet-admit-card-2026';

UPDATE Article SET
  qualification = COALESCE(qualification, 'Class 11 and above (post-matric)'),
  location = COALESCE(location, 'Uttar Pradesh'),
  apply_start_date = COALESCE(apply_start_date, '2026-09-15'),
  apply_last_date = COALESCE(apply_last_date, '2026-10-31'),
  key_dates = IF(COALESCE(JSON_LENGTH(key_dates), 0) = 0, CAST('[{"label": "Renewal applications close", "date": "2026-10-15"}, {"label": "Printout due at institution", "date": "2026-11-04"}]' AS JSON), key_dates),
  updated_at = updated_at
WHERE slug = 'up-scholarship-2026-27-post-matric-last-date';

UPDATE Article SET
  total_posts = COALESCE(total_posts, 12405),
  qualification = COALESCE(qualification, 'Graduate with BTC/D.El.Ed/B.El.Ed and UPTET/CTET'),
  location = COALESCE(location, 'Uttar Pradesh'),
  apply_start_date = COALESCE(apply_start_date, '2026-09-16'),
  apply_last_date = COALESCE(apply_last_date, '2026-10-15'),
  key_dates = IF(COALESCE(JSON_LENGTH(key_dates), 0) = 0, CAST('[{"label": "Correction window closes", "date": "2026-10-19"}, {"label": "Written exam begins (tentative)", "date": "2026-12-03"}]' AS JSON), key_dates),
  updated_at = updated_at
WHERE slug = 'upessc-assistant-teacher-primary-2026-adv-05-2026';

UPDATE Article SET
  total_posts = COALESCE(total_posts, 13),
  qualification = COALESCE(qualification, 'Varies by post'),
  apply_start_date = COALESCE(apply_start_date, '2026-09-26'),
  apply_last_date = COALESCE(apply_last_date, '2026-10-16'),
  updated_at = updated_at
WHERE slug = 'upsc-advt-12-2026-recruitment';

UPDATE Article SET
  total_posts = COALESCE(total_posts, 480),
  qualification = COALESCE(qualification, 'Engineering degree'),
  apply_start_date = COALESCE(apply_start_date, '2026-09-16'),
  apply_last_date = COALESCE(apply_last_date, '2026-10-06'),
  key_dates = IF(COALESCE(JSON_LENGTH(key_dates), 0) = 0, CAST('[{"label": "Prelims exam", "date": "2027-01-31"}, {"label": "Mains exam", "date": "2027-06-18"}]' AS JSON), key_dates),
  updated_at = updated_at
WHERE slug = 'upsc-ese-2027-notification-480-vacancies';

UPDATE Article SET
  apply_last_date = COALESCE(apply_last_date, '2026-10-06'),
  key_dates = IF(COALESCE(JSON_LENGTH(key_dates), 0) = 0, CAST('[{"label": "Prelims exam", "date": "2027-01-31"}, {"label": "Mains exam", "date": "2027-06-18"}]' AS JSON), key_dates),
  updated_at = updated_at
WHERE slug = 'upsc-ese-2027-notification-engineering-services-exam-date';

UPDATE Article SET
  total_posts = COALESCE(total_posts, 480),
  apply_start_date = COALESCE(apply_start_date, '2026-09-16'),
  apply_last_date = COALESCE(apply_last_date, '2026-10-06'),
  key_dates = IF(COALESCE(JSON_LENGTH(key_dates), 0) = 0, CAST('[{"label": "Prelims exam", "date": "2027-01-31"}, {"label": "Mains exam", "date": "2027-06-18"}]' AS JSON), key_dates),
  updated_at = updated_at
WHERE slug = 'upsc-ese-2027-syllabus-exam-pattern';

UPDATE Article SET
  qualification = COALESCE(qualification, 'NDA: 12th pass; CDS: degree, by academy'),
  apply_last_date = COALESCE(apply_last_date, '2026-12-22'),
  key_dates = IF(COALESCE(JSON_LENGTH(key_dates), 0) = 0, CAST('[{"label": "NDA 1 and CDS 1 written exam", "date": "2027-04-11"}]' AS JSON), key_dates),
  updated_at = updated_at
WHERE slug = 'upsc-nda-1-cds-1-2027-notification-exam-date';

UPDATE Article SET
  key_dates = IF(COALESCE(JSON_LENGTH(key_dates), 0) = 0, CAST('[{"label": "Written exam", "date": "2026-09-13"}, {"label": "Written result", "date": "2026-10-09"}]' AS JSON), key_dates),
  updated_at = updated_at
WHERE slug = 'upsc-nda-2-result-2026';

UPDATE Article SET
  key_dates = IF(COALESCE(JSON_LENGTH(key_dates), 0) = 0, CAST('[{"label": "Result", "date": "2026-10-09"}]' AS JSON), key_dates),
  updated_at = updated_at
WHERE slug = 'upsc-recruitment-results-august-2026';

UPDATE Article SET
  qualification = COALESCE(qualification, 'Class 11 and above'),
  location = COALESCE(location, 'West Bengal'),
  updated_at = updated_at
WHERE slug = 'wb-oasis-post-matric-scholarship-sc-2026-27';

UPDATE Article SET
  location = COALESCE(location, 'West Bengal'),
  updated_at = updated_at
WHERE slug = 'wb-oasis-scholarship-applications-open-2026-27';

UPDATE Article SET
  location = COALESCE(location, 'West Bengal'),
  key_dates = IF(COALESCE(JSON_LENGTH(key_dates), 0) = 0, CAST('[{"label": "Final result", "date": "2026-09-24"}]' AS JSON), key_dates),
  updated_at = updated_at
WHERE slug = 'wbp-constable-final-result-2026-recruitment-2024';

COMMIT;

CREATE DATABASE IF NOT EXISTS school_event_db;
USE school_event_db;


CREATE TABLE IF NOT EXISTS departments (
    department_id   INT AUTO_INCREMENT PRIMARY KEY,
    department_name VARCHAR(150) NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS courses (
    course_id       INT AUTO_INCREMENT PRIMARY KEY,
    course_name     VARCHAR(150) NOT NULL,
    department_id   INT NOT NULL,
    FOREIGN KEY (department_id) REFERENCES departments(department_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS students (
    student_id     INT AUTO_INCREMENT PRIMARY KEY,
    student_number VARCHAR(20)  NOT NULL UNIQUE,
    full_name      VARCHAR(150) NOT NULL,
    email          VARCHAR(150) NOT NULL UNIQUE,
    year_level     ENUM('1st Year','2nd Year','3rd Year','4th Year') NOT NULL,
    course_id      INT NOT NULL,
    password_hash  VARCHAR(255) NOT NULL DEFAULT '',
    created_at     TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (course_id) REFERENCES courses(course_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS admins (
    admin_id      INT AUTO_INCREMENT PRIMARY KEY,
    username      VARCHAR(100) NOT NULL UNIQUE,
    full_name     VARCHAR(150) NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    created_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS event_categories (
    category_id   INT AUTO_INCREMENT PRIMARY KEY,
    category_name VARCHAR(100) NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS events (
    event_id      INT AUTO_INCREMENT PRIMARY KEY,
    event_name    VARCHAR(200) NOT NULL,
    description   TEXT,
    event_date    DATE NOT NULL,
    event_time    TIME NOT NULL,
    venue_name    VARCHAR(150) NOT NULL,
    category_id   INT NOT NULL,
    max_attendees INT NOT NULL,
    organizer     VARCHAR(150),
    status        ENUM('Upcoming','Ongoing','Completed','Cancelled') DEFAULT 'Upcoming',
    created_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (category_id) REFERENCES event_categories(category_id)
);

CREATE TABLE IF NOT EXISTS registrations (
    registration_id INT AUTO_INCREMENT PRIMARY KEY,
    student_id      INT NOT NULL,
    event_id        INT NOT NULL,
    registered_at   TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    status          ENUM('Confirmed','Cancelled','Attended') DEFAULT 'Confirmed',
    UNIQUE KEY unique_registration (student_id, event_id),
    FOREIGN KEY (student_id) REFERENCES students(student_id) ON DELETE CASCADE,
    FOREIGN KEY (event_id)   REFERENCES events(event_id)   ON DELETE CASCADE
);

DELIMITER $$


DROP PROCEDURE IF EXISTS sp_create_event$$
CREATE PROCEDURE sp_create_event(
    IN p_event_name    VARCHAR(200),
    IN p_description   TEXT,
    IN p_event_date    DATE,
    IN p_event_time    TIME,
    IN p_venue_name    VARCHAR(150),
    IN p_category_id   INT,
    IN p_max_attendees INT,
    IN p_organizer     VARCHAR(150)
)
BEGIN
    INSERT INTO events (event_name, description, event_date, event_time,
                        venue_name, category_id, max_attendees, organizer)
    VALUES (p_event_name, p_description, p_event_date, p_event_time,
            p_venue_name, p_category_id, p_max_attendees, p_organizer);
    SELECT LAST_INSERT_ID() AS event_id;
END$$

DROP PROCEDURE IF EXISTS sp_get_all_events$$
CREATE PROCEDURE sp_get_all_events()
BEGIN
    SELECT
        e.event_id,
        e.event_name,
        e.description,
        e.event_date,
        e.event_time,
        e.venue_name,
        ec.category_name,
        e.category_id,
        e.max_attendees,
        e.organizer,
        e.status,
        COUNT(r.registration_id) AS registered_count,
        (e.max_attendees - COUNT(r.registration_id)) AS remaining_slots
    FROM events e
    JOIN event_categories ec ON e.category_id = ec.category_id
    LEFT JOIN registrations r ON e.event_id = r.event_id AND r.status = 'Confirmed'
    GROUP BY e.event_id, e.event_name, e.description, e.event_date, e.event_time,
             e.venue_name, ec.category_name, e.category_id, e.max_attendees, e.organizer, e.status
    ORDER BY e.event_date ASC, e.event_time ASC;
END$$

DROP PROCEDURE IF EXISTS sp_get_event_by_id$$
CREATE PROCEDURE sp_get_event_by_id(IN p_event_id INT)
BEGIN
    SELECT
        e.event_id,
        e.event_name,
        e.description,
        e.event_date,
        e.event_time,
        e.venue_name,
        e.category_id,
        ec.category_name,
        e.max_attendees,
        e.organizer,
        e.status,
        COUNT(r.registration_id) AS registered_count,
        (e.max_attendees - COUNT(r.registration_id)) AS remaining_slots
    FROM events e
    JOIN event_categories ec ON e.category_id = ec.category_id
    LEFT JOIN registrations r ON e.event_id = r.event_id AND r.status = 'Confirmed'
    WHERE e.event_id = p_event_id
    GROUP BY e.event_id, e.event_name, e.description, e.event_date, e.event_time,
             e.venue_name, e.category_id, ec.category_name,
             e.max_attendees, e.organizer, e.status;
END$$

DROP PROCEDURE IF EXISTS sp_update_event$$
CREATE PROCEDURE sp_update_event(
    IN p_event_id      INT,
    IN p_event_name    VARCHAR(200),
    IN p_description   TEXT,
    IN p_event_date    DATE,
    IN p_event_time    TIME,
    IN p_venue_name    VARCHAR(150),
    IN p_category_id   INT,
    IN p_max_attendees INT,
    IN p_organizer     VARCHAR(150),
    IN p_status        ENUM('Upcoming','Ongoing','Completed','Cancelled')
)
BEGIN
    DECLARE v_registered INT;
    SELECT COUNT(*) INTO v_registered FROM registrations
    WHERE event_id = p_event_id AND status = 'Confirmed';

    IF p_max_attendees < v_registered THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Max attendees cannot be less than current registrations.';
    ELSE
        UPDATE events
        SET event_name    = p_event_name,
            description   = p_description,
            event_date    = p_event_date,
            event_time    = p_event_time,
            venue_name    = p_venue_name,
            category_id   = p_category_id,
            max_attendees = p_max_attendees,
            organizer     = p_organizer,
            status        = p_status
        WHERE event_id = p_event_id;
        SELECT ROW_COUNT() AS rows_affected;
    END IF;
END$$

DROP PROCEDURE IF EXISTS sp_delete_event$$
CREATE PROCEDURE sp_delete_event(IN p_event_id INT)
BEGIN
    DELETE FROM events WHERE event_id = p_event_id;
    SELECT ROW_COUNT() AS rows_affected;
END$$

DROP PROCEDURE IF EXISTS sp_register_student$$
CREATE PROCEDURE sp_register_student(
    IN  p_student_id INT,
    IN  p_event_id   INT,
    OUT p_result     VARCHAR(100)
)
BEGIN
    DECLARE v_registered   INT DEFAULT 0;
    DECLARE v_max          INT DEFAULT 0;
    DECLARE v_already      INT DEFAULT 0;
    DECLARE v_event_status VARCHAR(20);

    SELECT status INTO v_event_status FROM events WHERE event_id = p_event_id;

    IF v_event_status != 'Upcoming' AND v_event_status != 'Ongoing' THEN
        SET p_result = 'ERROR: Event is not open for registration.';
    ELSE
        SELECT COUNT(*) INTO v_already FROM registrations
        WHERE student_id = p_student_id AND event_id = p_event_id AND status = 'Confirmed';

        IF v_already > 0 THEN
            SET p_result = 'ERROR: Student is already registered for this event.';
        ELSE
            SELECT max_attendees INTO v_max FROM events WHERE event_id = p_event_id;
            SELECT COUNT(*) INTO v_registered FROM registrations
            WHERE event_id = p_event_id AND status = 'Confirmed';

            IF v_registered >= v_max THEN
                SET p_result = 'ERROR: Event has reached maximum capacity.';
            ELSE
                INSERT INTO registrations (student_id, event_id, status)
                VALUES (p_student_id, p_event_id, 'Confirmed');
                SET p_result = 'SUCCESS: Registration confirmed.';
            END IF;
        END IF;
    END IF;
END$$

DROP PROCEDURE IF EXISTS sp_cancel_registration$$
CREATE PROCEDURE sp_cancel_registration(
    IN  p_student_id INT,
    IN  p_event_id   INT,
    OUT p_result     VARCHAR(100)
)
BEGIN
    DECLARE v_exists INT DEFAULT 0;
    SELECT COUNT(*) INTO v_exists FROM registrations
    WHERE student_id = p_student_id AND event_id = p_event_id AND status IN ('Confirmed', 'Attended');

    IF v_exists = 0 THEN
        SET p_result = 'ERROR: No active registration found.';
    ELSE
        DELETE FROM registrations
        WHERE student_id = p_student_id AND event_id = p_event_id;
        SET p_result = 'SUCCESS: Registration cancelled.';
    END IF;
END$$

DROP PROCEDURE IF EXISTS sp_mark_attended$$
CREATE PROCEDURE sp_mark_attended(IN p_registration_id INT)
BEGIN
    UPDATE registrations SET status = 'Attended' WHERE registration_id = p_registration_id;
    SELECT ROW_COUNT() AS rows_affected;
END$$

DROP PROCEDURE IF EXISTS sp_get_event_registrations$$
CREATE PROCEDURE sp_get_event_registrations(IN p_event_id INT)
BEGIN
    SELECT
        r.registration_id,
        s.student_id,
        s.student_number,
        s.full_name,
        s.email,
        s.year_level,
        c.course_name,
        d.department_name,
        r.registered_at,
        r.status
    FROM registrations r
    JOIN students s ON r.student_id = s.student_id
    JOIN courses c ON s.course_id = c.course_id
    JOIN departments d ON c.department_id = d.department_id
    WHERE r.event_id = p_event_id
    ORDER BY r.registered_at ASC;
END$$

DROP PROCEDURE IF EXISTS sp_get_student_registrations$$
CREATE PROCEDURE sp_get_student_registrations(IN p_student_id INT)
BEGIN
    SELECT
        r.registration_id,
        e.event_id,
        e.event_name,
        ec.category_name,
        e.event_date,
        e.event_time,
        e.venue_name,
        r.registered_at,
        r.status
    FROM registrations r
    JOIN events e ON r.event_id = e.event_id
    JOIN event_categories ec ON e.category_id = ec.category_id
    WHERE r.student_id = p_student_id
    ORDER BY e.event_date ASC;
END$$

DROP PROCEDURE IF EXISTS sp_create_student$$
CREATE PROCEDURE sp_create_student(
    IN p_student_number VARCHAR(20),
    IN p_full_name      VARCHAR(150),
    IN p_email          VARCHAR(150),
    IN p_year_level     VARCHAR(20),
    IN p_course_id      INT,
    IN p_password_hash  VARCHAR(255)
)
BEGIN
    INSERT INTO students (student_number, full_name, email, year_level, course_id, password_hash)
    VALUES (p_student_number, p_full_name, p_email, p_year_level, p_course_id, p_password_hash);
    SELECT LAST_INSERT_ID() AS student_id;
END$$

DROP PROCEDURE IF EXISTS sp_student_login$$
CREATE PROCEDURE sp_student_login(IN p_student_number VARCHAR(20))
BEGIN
    SELECT
        s.student_id,
        s.student_number,
        s.full_name,
        s.email,
        s.year_level,
        s.password_hash,
        c.course_name,
        d.department_name
    FROM students s
    JOIN courses c ON s.course_id = c.course_id
    JOIN departments d ON c.department_id = d.department_id
    WHERE s.student_number = p_student_number;
END$$

DROP PROCEDURE IF EXISTS sp_admin_login$$
CREATE PROCEDURE sp_admin_login(IN p_username VARCHAR(100))
BEGIN
    SELECT admin_id, username, full_name, password_hash
    FROM admins
    WHERE username = p_username;
END$$

DROP PROCEDURE IF EXISTS sp_get_all_students$$
CREATE PROCEDURE sp_get_all_students()
BEGIN
    SELECT
        s.student_id,
        s.student_number,
        s.full_name,
        s.email,
        s.year_level,
        c.course_name,
        d.department_name
    FROM students s
    JOIN courses c ON s.course_id = c.course_id
    JOIN departments d ON c.department_id = d.department_id
    ORDER BY s.full_name ASC;
END$$

DROP PROCEDURE IF EXISTS sp_search_student$$
CREATE PROCEDURE sp_search_student(IN p_query VARCHAR(100))
BEGIN
    SELECT
        s.student_id,
        s.student_number,
        s.full_name,
        s.email,
        s.year_level,
        c.course_name,
        d.department_name
    FROM students s
    JOIN courses c ON s.course_id = c.course_id
    JOIN departments d ON c.department_id = d.department_id
    WHERE s.student_number LIKE CONCAT('%', p_query, '%')
       OR s.full_name      LIKE CONCAT('%', p_query, '%')
       OR s.email          LIKE CONCAT('%', p_query, '%');
END$$

DROP PROCEDURE IF EXISTS sp_analytics_by_category$$
CREATE PROCEDURE sp_analytics_by_category()
BEGIN
    SELECT
        ec.category_name,
        COUNT(r.registration_id) AS total_registrations
    FROM event_categories ec
    LEFT JOIN events e ON ec.category_id = e.category_id
    LEFT JOIN registrations r ON e.event_id = r.event_id AND r.status IN ('Confirmed','Attended')
    GROUP BY ec.category_id, ec.category_name
    ORDER BY total_registrations DESC;
END$$

DROP PROCEDURE IF EXISTS sp_report_by_course$$
CREATE PROCEDURE sp_report_by_course()
BEGIN
    SELECT
        c.course_name,
        d.department_name,
        COUNT(r.registration_id) AS total_registrations
    FROM courses c
    JOIN departments d ON c.department_id = d.department_id
    LEFT JOIN students s ON s.course_id = c.course_id
    LEFT JOIN registrations r ON r.student_id = s.student_id AND r.status IN ('Confirmed','Attended')
    GROUP BY c.course_id, c.course_name, d.department_name
    ORDER BY total_registrations DESC;
END$$

DROP PROCEDURE IF EXISTS sp_report_by_year_level$$
CREATE PROCEDURE sp_report_by_year_level()
BEGIN
    SELECT
        s.year_level,
        COUNT(r.registration_id) AS total_registrations
    FROM students s
    LEFT JOIN registrations r ON r.student_id = s.student_id AND r.status IN ('Confirmed','Attended')
    GROUP BY s.year_level
    ORDER BY FIELD(s.year_level, '1st Year','2nd Year','3rd Year','4th Year');
END$$

DROP PROCEDURE IF EXISTS sp_report_by_department$$
CREATE PROCEDURE sp_report_by_department()
BEGIN
    SELECT
        d.department_name,
        COUNT(r.registration_id) AS total_registrations
    FROM departments d
    LEFT JOIN courses c ON c.department_id = d.department_id
    LEFT JOIN students s ON s.course_id = c.course_id
    LEFT JOIN registrations r ON r.student_id = s.student_id AND r.status IN ('Confirmed','Attended')
    GROUP BY d.department_id, d.department_name
    ORDER BY total_registrations DESC;
END$$

DROP PROCEDURE IF EXISTS sp_analytics_total_by_event$$
CREATE PROCEDURE sp_analytics_total_by_event(IN p_event_id INT)
BEGIN
    SELECT COUNT(*) AS total_registrations
    FROM registrations
    WHERE event_id = p_event_id AND status IN ('Confirmed','Attended');
END$$

DROP PROCEDURE IF EXISTS sp_analytics_by_department_event$$
CREATE PROCEDURE sp_analytics_by_department_event(IN p_event_id INT)
BEGIN
    SELECT
        d.department_name,
        COUNT(r.registration_id) AS total_registrations
    FROM departments d
    LEFT JOIN courses c ON c.department_id = d.department_id
    LEFT JOIN students s ON s.course_id = c.course_id
    LEFT JOIN registrations r ON r.student_id = s.student_id
        AND r.event_id = p_event_id
        AND r.status IN ('Confirmed','Attended')
    GROUP BY d.department_id, d.department_name
    ORDER BY total_registrations DESC;
END$$

DROP PROCEDURE IF EXISTS sp_analytics_by_year_event$$
CREATE PROCEDURE sp_analytics_by_year_event(IN p_event_id INT)
BEGIN
    SELECT
        s.year_level,
        COUNT(r.registration_id) AS total_registrations
    FROM students s
    JOIN registrations r ON r.student_id = s.student_id
        AND r.event_id = p_event_id
        AND r.status IN ('Confirmed','Attended')
    GROUP BY s.year_level
    ORDER BY FIELD(s.year_level, '1st Year','2nd Year','3rd Year','4th Year');
END$$

DROP PROCEDURE IF EXISTS sp_analytics_by_course_event$$
CREATE PROCEDURE sp_analytics_by_course_event(IN p_event_id INT)
BEGIN
    SELECT
        c.course_name,
        d.department_name,
        COUNT(r.registration_id) AS total_registrations
    FROM courses c
    JOIN departments d ON c.department_id = d.department_id
    LEFT JOIN students s ON s.course_id = c.course_id
    LEFT JOIN registrations r ON r.student_id = s.student_id
        AND r.event_id = p_event_id
        AND r.status IN ('Confirmed','Attended')
    GROUP BY c.course_id, c.course_name, d.department_name
    ORDER BY total_registrations DESC;
END$$

DROP PROCEDURE IF EXISTS sp_analytics_attended_count$$
CREATE PROCEDURE sp_analytics_attended_count(IN p_event_id INT)
BEGIN
    SELECT COUNT(*) AS attended_count
    FROM registrations
    WHERE event_id = p_event_id AND status = 'Attended';
END$$

DROP PROCEDURE IF EXISTS sp_get_event_availability$$
CREATE PROCEDURE sp_get_event_availability(IN p_event_id INT)
BEGIN
    SELECT
        e.event_id,
        e.event_name,
        e.max_attendees,
        COUNT(r.registration_id) AS registered_count,
        (e.max_attendees - COUNT(r.registration_id)) AS remaining_slots,
        CASE
            WHEN (e.max_attendees - COUNT(r.registration_id)) <= 0  THEN 'Out of Slots'
            WHEN (e.max_attendees - COUNT(r.registration_id)) <= 10 THEN 'Limited Slots'
            ELSE 'Available'
        END AS availability_status
    FROM events e
    LEFT JOIN registrations r ON e.event_id = r.event_id AND r.status = 'Confirmed'
    WHERE e.event_id = p_event_id
    GROUP BY e.event_id, e.event_name, e.max_attendees;
END$$

DROP PROCEDURE IF EXISTS sp_get_categories$$
CREATE PROCEDURE sp_get_categories()
BEGIN
    SELECT * FROM event_categories ORDER BY category_name;
END$$

DROP PROCEDURE IF EXISTS sp_get_departments$$
CREATE PROCEDURE sp_get_departments()
BEGIN
    SELECT * FROM departments ORDER BY department_name;
END$$

DROP PROCEDURE IF EXISTS sp_get_courses$$
CREATE PROCEDURE sp_get_courses()
BEGIN
    SELECT c.course_id, c.course_name, d.department_name
    FROM courses c JOIN departments d ON c.department_id = d.department_id
    ORDER BY d.department_name, c.course_name;
END$$

DELIMITER ;


INSERT IGNORE INTO departments (department_name) VALUES
('College of Engineering (CE)'),
('College of Informatics and Computing Sciences (CICS)'),
('College of Arts and Sciences (CAS)'),
('College of Accountancy, Business, Economics, and International Hospitality Management (CABEIHM)'),
('College of Teacher Education (CTE)');

INSERT IGNORE INTO courses (course_name, department_id) VALUES
('Bachelor of Science in Mechanical Engineering',  1),
('Bachelor of Science in Civil Engineering',       1),
('Bachelor of Science in Electrical Engineering',  1),
('Bachelor of Science in Electronics Engineering', 1),
('Bachelor of Science in Computer Engineering',    1),
('Bachelor of Science in Industrial Engineering',  1),

('Bachelor of Science in Computer Science',        2),
('Bachelor of Science in Information Technology',  2),

('Bachelor of Arts in Communication',              3),
('Bachelor of Science in Psychology',              3),
('Bachelor of Science in Criminology',             3),

('Bachelor of Science in Accountancy',             4),
('Bachelor of Science in Management Accounting',   4),
('Bachelor of Science in Business Administration', 4),
('Bachelor of Science in Hospitality Management',  4),
('Bachelor of Science in Tourism Management',      4),

('Bachelor of Elementary Education',               5),
('Bachelor of Secondary Education',                5);

INSERT IGNORE INTO event_categories (category_name) VALUES
('Academic Seminar'),
('Department Event'),
('School Event'),
('Sports & Recreation'),
('Cultural & Arts'),
('Leadership & Org');

INSERT IGNORE INTO admins (username, full_name, password_hash) VALUES
('admin', 'System Administrator', 'scrypt:32768:8:1$H6Wam7GRN9Z6hkeF$8410f84a036eee4d5100f458f692040fad86f9e250e052621855a4abb2ffbe97614c11b3a9fa75117f9b6df643c9c5a06d9b5a0a15c5998a5a5bc444287e72ed'),
('registrar', 'Registrar Office', 'scrypt:32768:8:1$ZWR22JsPM39npSqI$dec248de79f689d42d4ff8c708bc6f4e48e4c2e3292cb6c871cc57fbfd334f2f2e3b3c57a202c9fac1378b7245359cd0b65d12feeb76610a6705ecab5e25d01a');

INSERT IGNORE INTO students (student_number, full_name, email, year_level, course_id, password_hash) VALUES
('24-35606', 'Ilagan, Jandem Matthaeus M.', '24-35606@g.batstate-u.edu.ph', '2nd Year', 7, 'scrypt:32768:8:1$tfBdfzw6k5xxMmZZ$1b12b93f48f5f37564819115456be14b7459064f43b07b103fd30779cc661a79c6d6639dff38518d13214c3348e797a325b104de25275480d214acd327e987ff'),
('24-65748', 'Amarillo, Vince Ivan', '24-65748@g.batstate-u.edu.ph', '1st Year', 8, 'scrypt:32768:8:1$CKAIllxLZjjFhp2y$3d799ccb6c28d73070d557c6cc36685dc02bb48c05c07afb86496aba68d0cee185028369e2e4fdb28365b186c76158f2128ad56f8544788c2a6d4afa3b6913c2'),
('24-65721', 'Dela Torre, Ana Liza', '24-65721@g.batstate-u.edu.ph', '3rd Year', 5, 'scrypt:32768:8:1$dCVPiFkxnYfvFFSg$a83e4e14cef13bc0ef5d2e64dd8251954fdb17f0698752679731d0a32034cbc9dcde7105443f8f161d22fff5be6d797920a9f2caf9fd1db37dfc7c214f0a6d99'),
('24-09761', 'Santos, Paolo Andrei', '24-09761@batstate-u.edu.ph', '2nd Year', 14, 'scrypt:32768:8:1$IvUJF3UvxbYzQpT4$fbc0cc5f974771c1de9a0c5429646ddf55f884c9da19a2f6f42cdf7578efeedac06402d2490d96bc28d42682a5b1d2c05c80955c69d0cbb17b46c75f3111f47c'),
('24-16273', 'Garcia, Kristine Mae', '24-16273@batstate-u.edu.ph', '4th Year', 12, 'scrypt:32768:8:1$wfmLRzNJjhIWKB4e$fc94e9c1f3b60b19f0980a031646994ecf23d2752d257973e5a869c41d49b049860ffd935fcfb5958c388a7eeb145c90c1bc3d3329f7132494845b951aab0c8f'),
('24-76213', 'Bautista, Mark Anthony', '24-76213@batstate-u.edu.ph', '1st Year', 9, 'scrypt:32768:8:1$Grpu6yUN9A1j3Gya$fd439aca17a7291a41e4d95f1a7a66943137b1f5f84dccdbdcaff718ebfd1dcf0749ef747f9ac5be406184b14730903b4babc8fd7c8b83a2119189d19d399be6'),
('24-33412', 'Lim, Sophia Nicole', '24-33412@batstate-u.edu.ph', '3rd Year', 10, 'scrypt:32768:8:1$I2FhDaQOBguAZy8f$8776d5632f4f1adb9bf4d860fdf7ca2c4e23b6b0defc360280b91759fa1709220477e4e772a9d98683fa1c80a273f71a30a7a66e96bc28a067b9ac592d7fc8e9'),
('24-91726', 'Villanueva, Ryan Carlo', '24-91726@batstate-u.edu.ph', '2nd Year', 17, 'scrypt:32768:8:1$gLwFuyCK6ckayXBu$d31a1e380d0311b8a6fca6ed9dfb6e0ee381ac54ad587c805e9fd5efda2ba2acd0f6a38b0f85f30ab9d1e0c84cfd768f1c513547d5987ecdb0fb3600ccc86d38'),
('24-21817', 'Torres, Angela Joy', '24-21817@batstate-u.edu.ph', '4th Year', 18, 'scrypt:32768:8:1$tUnuGaqP5Kvzri89$8da111713d858803cfdb62f6cd91b091f3b6088b591fdf0c5d6f03953782fe4e2069e2df0579fe1e084ae6afd59fa4d504b7476648565b165685c2608e822eea'),
('24-02723', 'Mendoza, Carlo Luis', '24-02723@batstate-u.edu.ph', '1st Year', 2, 'scrypt:32768:8:1$JioaRUWtNYITZJlm$3813e30c2b1184f2f5c99c741e9871fd3878b0c97b20800f54e2bf1831338b853a828b10ed09dcac5d31e0ab36026b77514a73958c1fda65a11bedfee9538aac');


CREATE TABLE IF NOT EXISTS activity_logs (
    log_id       INT AUTO_INCREMENT PRIMARY KEY,
    user_type    VARCHAR(20)  NOT NULL,
    user_id      INT          NOT NULL,
    user_name    VARCHAR(150) NOT NULL,
    action       VARCHAR(100) NOT NULL,
    description  TEXT,
    logged_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

DELIMITER $$

DROP PROCEDURE IF EXISTS sp_log_activity$$
CREATE PROCEDURE sp_log_activity(
    IN p_user_type   VARCHAR(20),
    IN p_user_id     INT,
    IN p_user_name   VARCHAR(150),
    IN p_action      VARCHAR(100),
    IN p_description TEXT
)
BEGIN
    INSERT INTO activity_logs (user_type, user_id, user_name, action, description)
    VALUES (p_user_type, p_user_id, p_user_name, p_action, p_description);
END$$

DROP PROCEDURE IF EXISTS sp_get_activity_logs$$
CREATE PROCEDURE sp_get_activity_logs()
BEGIN
    SELECT
        log_id,
        user_type,
        user_name,
        action,
        description,
        logged_at
    FROM activity_logs
    ORDER BY logged_at DESC;
END$$

DELIMITER ;

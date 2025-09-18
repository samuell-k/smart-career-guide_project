-- phpMyAdmin SQL Dump
-- version 5.0.2
-- https://www.phpmyadmin.net/
--
-- Host: 127.0.0.1
-- Generation Time: Sep 18, 2025 at 08:09 AM
-- Server version: 10.4.14-MariaDB
-- PHP Version: 7.4.10

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Database: `career_guide`
--

-- --------------------------------------------------------

--
-- Table structure for table `career_paths`
--

CREATE TABLE `career_paths` (
  `id` int(11) NOT NULL,
  `name` varchar(100) NOT NULL,
  `description` text NOT NULL,
  `required_skills` text DEFAULT NULL,
  `growth_prospect` enum('Low','Medium','High') NOT NULL,
  `average_salary_range` varchar(50) DEFAULT NULL,
  `education_requirements` text DEFAULT NULL,
  `work_environment` text DEFAULT NULL,
  `job_outlook` text DEFAULT NULL,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp(),
  `updated_at` timestamp NOT NULL DEFAULT current_timestamp() ON UPDATE current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

--
-- Dumping data for table `career_paths`
--

INSERT INTO `career_paths` (`id`, `name`, `description`, `required_skills`, `growth_prospect`, `average_salary_range`, `education_requirements`, `work_environment`, `job_outlook`, `created_at`, `updated_at`) VALUES
(1, 'Software Developer', 'Design, develop, and maintain software applications and systems', 'Programming languages (Python, Java, JavaScript), Problem-solving, Software design patterns, Version control (Git), Database management', 'High', '$70,000 - $150,000', 'Bachelor\'s degree in Computer Science or related field', 'Office environment, remote work options, collaborative team settings', 'Excellent job growth expected due to increasing digitalization', '2025-09-17 14:07:07', '2025-09-17 14:07:07'),
(2, 'Senior Software Engineer', 'Lead software development projects and mentor junior developers', 'Advanced programming, System architecture, Leadership, Code review, Technical mentoring, Project management', 'High', '$100,000 - $200,000', 'Bachelor\'s degree + 5+ years experience', 'Office/remote hybrid, leadership responsibilities, cross-functional collaboration', 'Strong demand for experienced developers in all industries', '2025-09-17 14:07:07', '2025-09-17 14:07:07'),
(3, 'Data Scientist', 'Analyze complex data to help organizations make informed decisions', 'Python/R programming, Statistics, Machine learning, Data visualization, SQL, Business acumen', 'High', '$80,000 - $160,000', 'Bachelor\'s/Master\'s in Data Science, Statistics, or related field', 'Office environment, research-focused, collaborative with business teams', 'Rapidly growing field with high demand across industries', '2025-09-17 14:07:07', '2025-09-17 14:07:07'),
(4, 'Business Analyst', 'Bridge the gap between business needs and technical solutions', 'Business process analysis, Requirements gathering, Communication, Project management, Data analysis, Stakeholder management', 'Medium', '$60,000 - $120,000', 'Bachelor\'s degree in Business, Economics, or related field', 'Office environment, client-facing, cross-departmental collaboration', 'Steady growth as organizations focus on efficiency and digital transformation', '2025-09-17 14:07:07', '2025-09-17 14:07:07'),
(5, 'UX Designer', 'Design user-friendly interfaces and improve user experience', 'User research, Wireframing, Prototyping, Design tools (Figma, Sketch), Usability testing, Visual design', 'Medium', '$65,000 - $130,000', 'Bachelor\'s degree in Design, HCI, or related field', 'Creative studio environment, collaborative with development teams', 'Growing demand as companies prioritize user experience', '2025-09-17 14:07:07', '2025-09-17 14:07:07'),
(6, 'Management Consultant', 'Advise organizations on business strategy and operational improvements', 'Strategic thinking, Problem-solving, Communication, Presentation skills, Industry knowledge, Change management', 'Medium', '$80,000 - $180,000', 'Bachelor\'s/Master\'s degree, preferably MBA', 'Client sites, travel required, high-pressure environment', 'Stable demand from organizations seeking external expertise', '2025-09-17 14:07:07', '2025-09-17 14:07:07'),
(7, 'Research Scientist', 'Conduct scientific research to advance knowledge in specific fields', 'Research methodology, Data analysis, Scientific writing, Laboratory skills, Critical thinking, Grant writing', 'Medium', '$70,000 - $140,000', 'PhD in relevant scientific field', 'Laboratory/research facility, academic or corporate setting', 'Moderate growth, dependent on funding and research priorities', '2025-09-17 14:07:07', '2025-09-17 14:07:07'),
(8, 'Project Engineer', 'Manage engineering projects from conception to completion', 'Engineering principles, Project management, CAD software, Problem-solving, Team leadership, Quality control', 'Medium', '$65,000 - $125,000', 'Bachelor\'s degree in Engineering', 'Office and field work, manufacturing or construction sites', 'Steady demand in infrastructure and technology sectors', '2025-09-17 14:07:07', '2025-09-17 14:07:07'),
(9, 'Mechanical Engineer', 'Design and develop mechanical systems and devices', 'Mechanical design, CAD software, Materials science, Thermodynamics, Manufacturing processes, Problem-solving', 'Medium', '$60,000 - $115,000', 'Bachelor\'s degree in Mechanical Engineering', 'Office, laboratory, and manufacturing environments', 'Stable growth in automotive, aerospace, and manufacturing industries', '2025-09-17 14:07:07', '2025-09-17 14:07:07'),
(10, 'Sales Manager', 'Lead sales teams and develop strategies to increase revenue', 'Sales strategy, Team leadership, Customer relationship management, Negotiation, Market analysis, Communication', 'Medium', '$70,000 - $150,000', 'Bachelor\'s degree in Business or related field', 'Office environment, client meetings, travel may be required', 'Consistent demand across all industries for revenue generation', '2025-09-17 14:07:07', '2025-09-17 14:07:07'),
(11, 'Marketing Specialist', 'Develop and implement marketing campaigns to promote products or services', 'Digital marketing, Content creation, Social media management, Analytics, Brand management, Creative thinking', 'Medium', '$45,000 - $85,000', 'Bachelor\'s degree in Marketing or related field', 'Office environment, creative collaboration, digital focus', 'Growing field with emphasis on digital and social media marketing', '2025-09-17 14:07:07', '2025-09-17 14:07:07'),
(12, 'Creative Director', 'Lead creative teams and oversee artistic vision for projects', 'Creative leadership, Design expertise, Brand strategy, Team management, Visual communication, Trend awareness', 'Medium', '$80,000 - $160,000', 'Bachelor\'s degree in Design, Fine Arts, or related field + experience', 'Creative studio, advertising agency, collaborative environment', 'Moderate growth in creative industries and corporate branding', '2025-09-17 14:07:07', '2025-09-17 14:07:07'),
(13, 'Graphic Designer', 'Create visual content for print and digital media', 'Design software (Adobe Creative Suite), Typography, Color theory, Layout design, Brand identity, Creative thinking', 'Low', '$35,000 - $70,000', 'Bachelor\'s degree in Graphic Design or related field', 'Design studio, office environment, freelance opportunities', 'Moderate growth with increasing demand for digital content', '2025-09-17 14:07:07', '2025-09-17 14:07:07'),
(14, 'Clinical Psychologist', 'Diagnose and treat mental health disorders', 'Psychology knowledge, Counseling techniques, Assessment skills, Empathy, Communication, Ethical practice', 'Medium', '$70,000 - $130,000', 'Doctoral degree in Psychology + licensure', 'Clinical settings, private practice, healthcare facilities', 'Growing demand due to increased mental health awareness', '2025-09-17 14:07:07', '2025-09-17 14:07:07'),
(15, 'HR Specialist', 'Manage human resources functions including recruitment and employee relations', 'HR policies, Recruitment, Employee relations, Communication, Conflict resolution, Legal compliance', 'Medium', '$45,000 - $85,000', 'Bachelor\'s degree in HR, Business, or related field', 'Office environment, employee-focused, administrative duties', 'Steady growth as organizations focus on employee experience', '2025-09-17 14:07:07', '2025-09-17 14:07:07'),
(16, 'Counselor', 'Provide guidance and support to individuals facing personal challenges', 'Counseling techniques, Active listening, Empathy, Crisis intervention, Assessment skills, Ethical practice', 'Medium', '$40,000 - $75,000', 'Master\'s degree in Counseling or related field + licensure', 'Clinical settings, schools, community centers', 'Growing demand for mental health and substance abuse counselors', '2025-09-17 14:07:07', '2025-09-17 14:07:07'),
(17, 'Physician', 'Diagnose and treat medical conditions', 'Medical knowledge, Diagnostic skills, Patient care, Communication, Decision-making, Continuous learning', 'High', '$200,000 - $400,000', 'Medical degree + residency + licensure', 'Hospitals, clinics, private practice, high-stress environment', 'Strong demand due to aging population and healthcare needs', '2025-09-17 14:07:07', '2025-09-17 14:07:07'),
(18, 'Nurse', 'Provide patient care and support medical treatments', 'Patient care, Medical procedures, Communication, Compassion, Critical thinking, Teamwork', 'High', '$60,000 - $100,000', 'Nursing degree + licensure', 'Hospitals, clinics, various healthcare settings', 'Excellent job growth due to healthcare industry expansion', '2025-09-17 14:07:07', '2025-09-17 14:07:07'),
(19, 'Medical Technician', 'Perform laboratory tests and assist with medical procedures', 'Laboratory skills, Attention to detail, Technical equipment operation, Data recording, Safety protocols', 'Medium', '$35,000 - $65,000', 'Associate degree or certificate in Medical Technology', 'Laboratories, hospitals, clinical settings', 'Steady growth in healthcare support roles', '2025-09-17 14:07:07', '2025-09-17 14:07:07'),
(20, 'Corporate Lawyer', 'Provide legal counsel to businesses and organizations', 'Legal research, Contract law, Negotiation, Writing skills, Analytical thinking, Business acumen', 'Medium', '$100,000 - $250,000', 'Law degree + bar admission', 'Law firms, corporate offices, client meetings', 'Stable demand for business legal services', '2025-09-17 14:07:07', '2025-09-17 14:07:07'),
(21, 'Public Defender', 'Represent clients who cannot afford private legal counsel', 'Criminal law, Court procedures, Client advocacy, Research skills, Communication, Ethical practice', 'Low', '$50,000 - $90,000', 'Law degree + bar admission', 'Courtrooms, legal offices, client meetings', 'Steady demand in public legal services', '2025-09-17 14:07:07', '2025-09-17 14:07:07'),
(22, 'Legal Assistant', 'Support lawyers with research, documentation, and case preparation', 'Legal research, Document preparation, Organization, Communication, Computer skills, Attention to detail', 'Low', '$35,000 - $60,000', 'Certificate or Associate degree in Legal Studies', 'Law offices, corporate legal departments', 'Moderate growth in legal support roles', '2025-09-17 14:07:07', '2025-09-17 14:07:07'),
(23, 'Teacher', 'Educate students in academic subjects and life skills', 'Subject expertise, Classroom management, Communication, Patience, Creativity, Assessment skills', 'Medium', '$40,000 - $70,000', 'Bachelor\'s degree + teaching certification', 'Schools, classrooms, educational institutions', 'Steady demand with regional variations', '2025-09-17 14:07:07', '2025-09-17 14:07:07'),
(24, 'Education Administrator', 'Manage educational institutions and programs', 'Leadership, Educational policy, Budget management, Communication, Strategic planning, Problem-solving', 'Medium', '$60,000 - $120,000', 'Master\'s degree in Education Administration + experience', 'Schools, district offices, administrative settings', 'Moderate growth in educational leadership roles', '2025-09-17 14:07:07', '2025-09-17 14:07:07'),
(25, 'Teaching Assistant', 'Support teachers and help students with learning activities', 'Communication, Patience, Subject knowledge, Classroom support, Organization, Flexibility', 'Low', '$25,000 - $45,000', 'High school diploma, some college preferred', 'Classrooms, schools, educational support settings', 'Steady demand in educational support', '2025-09-17 14:07:07', '2025-09-17 14:07:07'),
(26, 'Research Engineer', 'Conduct engineering research to develop new technologies', 'Research methodology, Engineering principles, Innovation, Technical writing, Problem-solving, Collaboration', 'Medium', '$75,000 - $140,000', 'Master\'s/PhD in Engineering', 'Research facilities, laboratories, corporate R&D', 'Moderate growth in technology and innovation sectors', '2025-09-17 14:07:07', '2025-09-17 14:07:07'),
(27, 'Quantitative Analyst', 'Use mathematical models to analyze financial markets and risks', 'Mathematics, Statistics, Programming, Financial modeling, Risk analysis, Analytical thinking', 'Medium', '$80,000 - $160,000', 'Master\'s degree in Mathematics, Finance, or related field', 'Financial institutions, trading floors, office environment', 'Steady demand in financial services and investment firms', '2025-09-17 14:07:07', '2025-09-17 14:07:07'),
(28, 'Statistician', 'Collect, analyze, and interpret data to solve real-world problems', 'Statistics, Data analysis, Programming (R, Python), Research design, Communication, Critical thinking', 'Medium', '$65,000 - $125,000', 'Master\'s degree in Statistics or related field', 'Government agencies, research institutions, corporate offices', 'Growing demand for data analysis across industries', '2025-09-17 14:07:07', '2025-09-17 14:07:07'),
(29, 'Laboratory Technician', 'Conduct tests and experiments in laboratory settings', 'Laboratory procedures, Equipment operation, Data recording, Safety protocols, Attention to detail, Technical skills', 'Low', '$35,000 - $60,000', 'Associate degree in Laboratory Science or related field', 'Laboratories, research facilities, healthcare settings', 'Steady growth in healthcare and research sectors', '2025-09-17 14:07:07', '2025-09-17 14:07:07'),
(30, 'IT Support Specialist', 'Provide technical support and troubleshoot computer systems', 'Technical troubleshooting, Computer hardware/software, Network basics, Customer service, Problem-solving, Communication', 'Medium', '$40,000 - $75,000', 'Associate degree or certifications in IT', 'Office environments, help desk, on-site support', 'Steady demand as organizations rely more on technology', '2025-09-17 14:07:07', '2025-09-17 14:07:07'),
(31, 'General Professional', 'Various professional roles across different industries', 'Adaptability, Communication, Problem-solving, Teamwork, Continuous learning, Professional ethics', 'Medium', '$45,000 - $85,000', 'Bachelor\'s degree in relevant field', 'Various office and professional environments', 'Broad category with diverse opportunities across sectors', '2025-09-17 14:07:07', '2025-09-17 14:07:07');

-- --------------------------------------------------------

--
-- Table structure for table `career_suggestions`
--

CREATE TABLE `career_suggestions` (
  `id` int(11) NOT NULL,
  `student_id` int(11) DEFAULT NULL,
  `career_path` varchar(100) NOT NULL,
  `confidence_score` float NOT NULL,
  `reasons` text DEFAULT NULL,
  `generated_at` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- --------------------------------------------------------

--
-- Table structure for table `interests`
--

CREATE TABLE `interests` (
  `id` int(11) NOT NULL,
  `student_id` int(11) DEFAULT NULL,
  `interest_name` varchar(100) NOT NULL,
  `interest_level` enum('Low','Medium','High') NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- --------------------------------------------------------

--
-- Table structure for table `skills`
--

CREATE TABLE `skills` (
  `id` int(11) NOT NULL,
  `student_id` int(11) DEFAULT NULL,
  `skill_name` varchar(100) NOT NULL,
  `proficiency_level` enum('Beginner','Intermediate','Advanced') NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- --------------------------------------------------------

--
-- Table structure for table `students`
--

CREATE TABLE `students` (
  `id` int(11) NOT NULL,
  `name` varchar(100) NOT NULL,
  `email` varchar(100) NOT NULL,
  `password` varchar(255) NOT NULL,
  `percentage` float DEFAULT NULL CHECK (`percentage` >= 0 and `percentage` <= 100),
  `major` varchar(100) DEFAULT NULL,
  `graduation_year` int(11) DEFAULT NULL,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp(),
  `is_admin` tinyint(1) DEFAULT 0
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

--
-- Indexes for dumped tables
--

--
-- Indexes for table `career_paths`
--
ALTER TABLE `career_paths`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `name` (`name`),
  ADD KEY `idx_career_paths_name` (`name`);

--
-- Indexes for table `career_suggestions`
--
ALTER TABLE `career_suggestions`
  ADD PRIMARY KEY (`id`),
  ADD KEY `idx_suggestions_student_id` (`student_id`),
  ADD KEY `idx_suggestions_generated_at` (`generated_at`);

--
-- Indexes for table `interests`
--
ALTER TABLE `interests`
  ADD PRIMARY KEY (`id`),
  ADD KEY `idx_interests_student_id` (`student_id`);

--
-- Indexes for table `skills`
--
ALTER TABLE `skills`
  ADD PRIMARY KEY (`id`),
  ADD KEY `idx_skills_student_id` (`student_id`);

--
-- Indexes for table `students`
--
ALTER TABLE `students`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `email` (`email`),
  ADD KEY `idx_students_email` (`email`);

--
-- AUTO_INCREMENT for dumped tables
--

--
-- AUTO_INCREMENT for table `career_paths`
--
ALTER TABLE `career_paths`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=32;

--
-- AUTO_INCREMENT for table `career_suggestions`
--
ALTER TABLE `career_suggestions`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT for table `interests`
--
ALTER TABLE `interests`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT for table `skills`
--
ALTER TABLE `skills`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT for table `students`
--
ALTER TABLE `students`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT;

--
-- Constraints for dumped tables
--

--
-- Constraints for table `career_suggestions`
--
ALTER TABLE `career_suggestions`
  ADD CONSTRAINT `career_suggestions_ibfk_1` FOREIGN KEY (`student_id`) REFERENCES `students` (`id`) ON DELETE CASCADE;

--
-- Constraints for table `interests`
--
ALTER TABLE `interests`
  ADD CONSTRAINT `interests_ibfk_1` FOREIGN KEY (`student_id`) REFERENCES `students` (`id`) ON DELETE CASCADE;

--
-- Constraints for table `skills`
--
ALTER TABLE `skills`
  ADD CONSTRAINT `skills_ibfk_1` FOREIGN KEY (`student_id`) REFERENCES `students` (`id`) ON DELETE CASCADE;
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;

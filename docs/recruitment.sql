-- phpMyAdmin SQL Dump
-- version 5.2.3
-- https://www.phpmyadmin.net/
--
-- Máy chủ: 127.0.0.1
-- Thời gian đã tạo: Th12 04, 2026 lúc 02:20 PM
-- Phiên bản máy phục vụ: 10.11.16-MariaDB
-- Phiên bản PHP: 8.5.12

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Cơ sở dữ liệu: `recruitment`
--

-- --------------------------------------------------------

--
-- Cấu trúc bảng cho bảng `applications`
--

CREATE TABLE `applications` (
  `id` bigint(20) UNSIGNED NOT NULL,
  `job_id` bigint(20) UNSIGNED NOT NULL,
  `candidate_id` bigint(20) UNSIGNED NOT NULL,
  `cv_id` bigint(20) UNSIGNED DEFAULT NULL,
  `cv_snapshot_path` varchar(500) NOT NULL,
  `cover_letter` text DEFAULT NULL,
  `status` enum('SUBMITTED','VIEWED','INTERVIEW','HIRED','REJECTED','WITHDRAWN') NOT NULL DEFAULT 'SUBMITTED',
  `note` varchar(1000) DEFAULT NULL,
  `reject_reason` varchar(500) DEFAULT NULL,
  `applied_at` datetime NOT NULL DEFAULT current_timestamp(),
  `updated_at` datetime NOT NULL DEFAULT current_timestamp() ON UPDATE current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Đang đổ dữ liệu cho bảng `applications`
--

INSERT INTO `applications` (`id`, `job_id`, `candidate_id`, `cv_id`, `cv_snapshot_path`, `cover_letter`, `status`, `note`, `reject_reason`, `applied_at`, `updated_at`) VALUES
(1, 1, 2, 1, 'snapshots/34f59b4cfdc540b9bec5898e9b445068.docx', 'Tôi phù hợp.', 'HIRED', 'Congratulations', NULL, '2026-12-04 14:00:39', '2026-12-04 14:05:41');

-- --------------------------------------------------------

--
-- Cấu trúc bảng cho bảng `application_status_history`
--

CREATE TABLE `application_status_history` (
  `id` bigint(20) UNSIGNED NOT NULL,
  `application_id` bigint(20) UNSIGNED NOT NULL,
  `from_status` varchar(20) DEFAULT NULL,
  `to_status` varchar(20) NOT NULL,
  `changed_by` bigint(20) UNSIGNED DEFAULT NULL,
  `note` varchar(1000) DEFAULT NULL,
  `changed_at` datetime NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Đang đổ dữ liệu cho bảng `application_status_history`
--

INSERT INTO `application_status_history` (`id`, `application_id`, `from_status`, `to_status`, `changed_by`, `note`, `changed_at`) VALUES
(1, 1, NULL, 'SUBMITTED', 2, 'Ứng viên nộp hồ sơ', '2026-12-04 14:00:39'),
(2, 1, 'SUBMITTED', 'VIEWED', 3, 'Nhà tuyển dụng đã xem hồ sơ', '2026-12-04 14:02:24'),
(3, 1, 'VIEWED', 'INTERVIEW', 3, 'Mời ứng viên tới 123 Nguyễn Văn Linh để tiếp tục phỏng vấn về công việc. Xin cảm ơn', '2026-12-04 14:03:45'),
(4, 1, 'INTERVIEW', 'HIRED', 3, 'Congratulations', '2026-12-04 14:05:41');

-- --------------------------------------------------------

--
-- Cấu trúc bảng cho bảng `candidate_cvs`
--

CREATE TABLE `candidate_cvs` (
  `id` bigint(20) UNSIGNED NOT NULL,
  `candidate_id` bigint(20) UNSIGNED NOT NULL,
  `name` varchar(200) NOT NULL,
  `file_path` varchar(500) NOT NULL,
  `mime_type` varchar(100) NOT NULL,
  `file_size` int(10) UNSIGNED NOT NULL,
  `is_default` tinyint(1) NOT NULL DEFAULT 0,
  `created_at` datetime NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Đang đổ dữ liệu cho bảng `candidate_cvs`
--

INSERT INTO `candidate_cvs` (`id`, `candidate_id`, `name`, `file_path`, `mime_type`, `file_size`, `is_default`, `created_at`) VALUES
(1, 2, 'Test', 'cvs/904a07ef81c941a89ff63d9537a9eece.docx', 'application/vnd.openxmlformats-officedocument.wordprocessingml.document', 18173, 1, '2026-12-04 13:48:08');

-- --------------------------------------------------------

--
-- Cấu trúc bảng cho bảng `candidate_profiles`
--

CREATE TABLE `candidate_profiles` (
  `id` bigint(20) UNSIGNED NOT NULL,
  `user_id` bigint(20) UNSIGNED NOT NULL,
  `phone` varchar(20) DEFAULT NULL,
  `address` varchar(255) DEFAULT NULL,
  `date_of_birth` date DEFAULT NULL,
  `gender` enum('MALE','FEMALE','OTHER') DEFAULT NULL,
  `avatar_url` varchar(500) DEFAULT NULL,
  `headline` varchar(150) DEFAULT NULL,
  `summary` text DEFAULT NULL,
  `created_at` datetime NOT NULL DEFAULT current_timestamp(),
  `updated_at` datetime NOT NULL DEFAULT current_timestamp() ON UPDATE current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Đang đổ dữ liệu cho bảng `candidate_profiles`
--

INSERT INTO `candidate_profiles` (`id`, `user_id`, `phone`, `address`, `date_of_birth`, `gender`, `avatar_url`, `headline`, `summary`, `created_at`, `updated_at`) VALUES
(1, 2, '0906863573', 'Đà Nẵng', '2006-10-11', 'MALE', '/uploads/avatars/ab9f0f48d6314fbd8c922661b35c9cde.jpg', NULL, 'Sinh viên', '2026-12-04 13:45:22', '2026-12-04 16:52:08');

-- --------------------------------------------------------

--
-- Cấu trúc bảng cho bảng `categories`
--

CREATE TABLE `categories` (
  `id` int(10) UNSIGNED NOT NULL,
  `name` varchar(120) NOT NULL,
  `slug` varchar(140) NOT NULL,
  `is_active` tinyint(1) NOT NULL DEFAULT 1
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Đang đổ dữ liệu cho bảng `categories`
--

INSERT INTO `categories` (`id`, `name`, `slug`, `is_active`) VALUES
(1, 'Công nghệ thông tin', 'cong-nghe-thong-tin', 1),
(2, 'Kinh doanh / Bán hàng', 'kinh-doanh-ban-hang', 1),
(3, 'Marketing / Truyền thông', 'marketing-truyen-thong', 1),
(4, 'Kế toán / Kiểm toán', 'ke-toan-kiem-toan', 1),
(5, 'Nhân sự / Hành chính', 'nhan-su-hanh-chinh', 1),
(6, 'Thiết kế / Sáng tạo', 'thiet-ke-sang-tao', 1),
(7, 'Giáo dục / Đào tạo', 'giao-duc-dao-tao', 1),
(8, 'Sản xuất / Kỹ thuật', 'san-xuat-ky-thuat', 1),
(9, 'Y tế / Dược', 'y-te-duoc', 1),
(10, 'Khác', 'khac', 1);

-- --------------------------------------------------------

--
-- Cấu trúc bảng cho bảng `companies`
--

CREATE TABLE `companies` (
  `id` bigint(20) UNSIGNED NOT NULL,
  `owner_id` bigint(20) UNSIGNED NOT NULL,
  `name` varchar(200) NOT NULL,
  `logo_url` varchar(500) DEFAULT NULL,
  `description` text DEFAULT NULL,
  `address` varchar(255) DEFAULT NULL,
  `website` varchar(255) DEFAULT NULL,
  `created_at` datetime NOT NULL DEFAULT current_timestamp(),
  `updated_at` datetime NOT NULL DEFAULT current_timestamp() ON UPDATE current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Đang đổ dữ liệu cho bảng `companies`
--

INSERT INTO `companies` (`id`, `owner_id`, `name`, `logo_url`, `description`, `address`, `website`, `created_at`, `updated_at`) VALUES
(1, 3, 'Trách nhiệm hữu hạn Trần Minh Trí', '/uploads/logos/51819628e035407eb47a1f5eb3cd38e2.png', '.......', '123 Nguyễn Văn Linh, Đà Nẵng', 'https://www.facebook.com/tran.tri.770852', '2026-12-04 13:51:23', '2026-12-04 13:53:39'),
(2, 4, 'Công ty Cổ phần Công nghệ NovaTech', NULL, 'NovaTech phát triển nền tảng phần mềm doanh nghiệp, ứng dụng web hiện đại và giải pháp chuyển đổi số cho khách hàng trong và ngoài nước.', 'Quận 1, TP. Hồ Chí Minh', 'https://novatech.vn', '2026-12-04 15:43:23', '2026-12-04 15:43:23'),
(3, 5, 'Công ty TNHH Thương mại & Dịch vụ Minh Phát', NULL, 'Minh Phát cung cấp giải pháp phân phối B2B, phát triển kênh bán hàng và dịch vụ tư vấn doanh nghiệp trên toàn quốc.', 'Quận Cầu Giấy, Hà Nội', 'https://minhphat.vn', '2026-12-04 15:43:23', '2026-12-04 15:43:23'),
(4, 6, 'Công ty TNHH Truyền thông Sáng tạo Pixel', NULL, 'Pixel Media là agency chuyên về truyền thông thương hiệu, performance marketing, thiết kế sản phẩm số và sản xuất nội dung đa nền tảng.', 'Quận 3, TP. Hồ Chí Minh', 'https://pixelmedia.vn', '2026-12-04 15:43:23', '2026-12-04 15:43:23'),
(5, 7, 'Công ty TNHH Kiểm toán & Tư vấn Tài chính Việt An', NULL, 'Việt An cung cấp dịch vụ kế toán, kiểm toán độc lập, kiểm toán nội bộ và tư vấn quản trị tài chính chuẩn mực cho doanh nghiệp vừa và lớn.', 'Quận Đống Đa, Hà Nội', 'https://vietan-audit.vn', '2026-12-04 15:43:23', '2026-12-04 15:43:23'),
(6, 8, 'Hệ thống Giáo dục Quốc tế EduBright', NULL, 'EduBright đào tạo ngoại ngữ học thuật, kỹ năng nghề nghiệp và chương trình phát triển năng lực đội ngũ cho học viên và doanh nghiệp.', 'Quận Ba Đình, Hà Nội', 'https://edubright.vn', '2026-12-04 15:43:23', '2026-12-04 15:43:23'),
(7, 9, 'Công ty Cổ phần Cơ khí & Tự động hóa Đại Việt', NULL, 'Đại Việt thiết kế, lắp đặt dây chuyền tự động hóa công nghiệp, hệ thống PLC/SCADA và kiểm soát chất lượng sản xuất theo tiêu chuẩn ISO.', 'TP. Thuận An, Bình Dương', 'https://daiviet-tech.vn', '2026-12-04 15:43:23', '2026-12-04 15:43:23'),
(8, 10, 'Công ty Cổ phần Dược phẩm Tâm An', NULL, 'Dược phẩm Tâm An phân phối dược phẩm, thực phẩm bảo vệ sức khỏe và vận hành hệ thống nhà thuốc chuẩn GPP tại nhiều tỉnh thành.', 'Quận 10, TP. Hồ Chí Minh', 'https://tamanpharma.vn', '2026-12-04 15:43:23', '2026-12-04 15:43:23'),
(9, 11, 'Công ty TNHH Logistics & Dịch vụ Nam Phương', NULL, 'Nam Phương cung cấp dịch vụ vận tải đa phương thức, thủ tục hải quan, kho bãi và chăm sóc khách hàng chuỗi cung ứng.', 'TP. Biên Hòa, Đồng Nai', 'https://namphuong-logistics.vn', '2026-12-04 15:43:23', '2026-12-04 15:43:23');

-- --------------------------------------------------------

--
-- Cấu trúc bảng cho bảng `educations`
--

CREATE TABLE `educations` (
  `id` bigint(20) UNSIGNED NOT NULL,
  `profile_id` bigint(20) UNSIGNED NOT NULL,
  `school` varchar(200) NOT NULL,
  `degree` varchar(150) DEFAULT NULL,
  `major` varchar(150) DEFAULT NULL,
  `start_date` date DEFAULT NULL,
  `end_date` date DEFAULT NULL,
  `description` text DEFAULT NULL
) ;

--
-- Đang đổ dữ liệu cho bảng `educations`
--

INSERT INTO `educations` (`id`, `profile_id`, `school`, `degree`, `major`, `start_date`, `end_date`, `description`) VALUES
(1, 1, 'Đại học Duy Tân', 'Kỹ sư', 'Công nghệ phần mềm CMU', '2024-08-22', NULL, '.......');

-- --------------------------------------------------------

--
-- Cấu trúc bảng cho bảng `email_verification_tokens`
--

CREATE TABLE `email_verification_tokens` (
  `id` bigint(20) UNSIGNED NOT NULL,
  `user_id` bigint(20) UNSIGNED NOT NULL,
  `token_hash` char(64) NOT NULL,
  `expires_at` datetime NOT NULL,
  `used_at` datetime DEFAULT NULL,
  `created_at` datetime NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Đang đổ dữ liệu cho bảng `email_verification_tokens`
--

INSERT INTO `email_verification_tokens` (`id`, `user_id`, `token_hash`, `expires_at`, `used_at`, `created_at`) VALUES
(1, 2, 'bf95e0a4f44c3cd49a53701c93000ce89e358992189ce5b9c403141207c43d31', '2026-12-05 13:45:22', NULL, '2026-12-04 13:45:22'),
(2, 3, 'f2233c8d022118c59e7401cb12482ab6958823b62d548812243637e781b7fd36', '2026-12-05 13:51:23', NULL, '2026-12-04 13:51:23');

-- --------------------------------------------------------

--
-- Cấu trúc bảng cho bảng `experiences`
--

CREATE TABLE `experiences` (
  `id` bigint(20) UNSIGNED NOT NULL,
  `profile_id` bigint(20) UNSIGNED NOT NULL,
  `company` varchar(200) NOT NULL,
  `position` varchar(150) NOT NULL,
  `start_date` date DEFAULT NULL,
  `end_date` date DEFAULT NULL,
  `description` text DEFAULT NULL
) ;

-- --------------------------------------------------------

--
-- Cấu trúc bảng cho bảng `jobs`
--

CREATE TABLE `jobs` (
  `id` bigint(20) UNSIGNED NOT NULL,
  `company_id` bigint(20) UNSIGNED NOT NULL,
  `category_id` int(10) UNSIGNED NOT NULL,
  `location_id` int(10) UNSIGNED NOT NULL,
  `title` varchar(200) NOT NULL,
  `description` text NOT NULL,
  `benefits` text DEFAULT NULL,
  `salary_min` int(10) UNSIGNED DEFAULT NULL,
  `salary_max` int(10) UNSIGNED DEFAULT NULL,
  `job_type` enum('FULL_TIME','PART_TIME','INTERN','CONTRACT','FREELANCE') NOT NULL DEFAULT 'FULL_TIME',
  `quantity` smallint(5) UNSIGNED NOT NULL DEFAULT 1,
  `deadline` date NOT NULL,
  `status` enum('DRAFT','PENDING','APPROVED','REJECTED','HIDDEN','CLOSED') NOT NULL DEFAULT 'DRAFT',
  `view_count` int(10) UNSIGNED NOT NULL DEFAULT 0,
  `published_at` datetime DEFAULT NULL,
  `closed_at` datetime DEFAULT NULL,
  `created_at` datetime NOT NULL DEFAULT current_timestamp(),
  `updated_at` datetime NOT NULL DEFAULT current_timestamp() ON UPDATE current_timestamp()
) ;

--
-- Đang đổ dữ liệu cho bảng `jobs`
--

INSERT INTO `jobs` (`id`, `company_id`, `category_id`, `location_id`, `title`, `description`, `benefits`, `salary_min`, `salary_max`, `job_type`, `quantity`, `deadline`, `status`, `view_count`, `published_at`, `closed_at`, `created_at`, `updated_at`) VALUES
(1, 1, 1, 3, 'Lập trình viên Python', 'Đúng giờ làm việc, không ăn mặc cẩu thả ở nơi làm việc,....', 'Bảo hiểm đầy đủ, lương đúng hạn', 2500000, 5500000, 'FULL_TIME', 4, '2026-12-12', 'APPROVED', 18, '2026-12-04 13:58:07', NULL, '2026-12-04 13:57:14', '2026-12-04 19:18:05'),
(3, 2, 1, 2, 'Kỹ sư Frontend React / TypeScript', 'Tham gia phát triển giao diện web cho các sản phẩm SaaS B2B bằng React và TypeScript. Phối hợp chặt chẽ với đội UI/UX và Backend để tối ưu hiệu năng, khả năng tái sử dụng component và trải nghiệm người dùng trên đa thiết bị.', 'Lương tháng 13 và thưởng hiệu suất theo quý; đóng BHXH đầy đủ; hỗ trợ thiết bị làm việc và ngân sách học tập 5 triệu/năm; làm việc linh hoạt hybrid.', 18000000, 30000000, 'FULL_TIME', 2, '2027-01-18', 'APPROVED', 2, '2026-12-04 11:43:22', NULL, '2026-12-04 15:43:23', '2026-12-04 19:18:16'),
(4, 2, 1, 9, 'Chuyên viên Kiểm thử Phần mềm (QA / Tester)', 'Phân tích tài liệu yêu cầu, lập test plan và viết test case cho hệ thống web và API. Thực hiện kiểm thử chức năng, hồi quy, kiểm thử API bằng Postman và theo dõi xử lý lỗi trên Jira cùng đội ngũ phát triển.', 'Làm việc từ xa toàn thời gian; phụ cấp internet và thiết bị; khám sức khỏe định kỳ hàng năm và thưởng dự án.', 12000000, 20000000, 'FULL_TIME', 2, '2027-01-23', 'APPROVED', 1, '2026-12-04 07:43:22', NULL, '2026-12-04 15:43:23', '2026-12-04 16:55:18'),
(5, 3, 2, 1, 'Nhân viên Kinh doanh B2B (Sales Executive)', 'Tìm kiếm, tiếp cận và tư vấn giải pháp cung ứng sản phẩm cho khách hàng doanh nghiệp. Lập báo giá, đàm phán hợp đồng, theo dõi tiến độ giao nhận và duy trì mối quan hệ lâu dài nhằm đạt chỉ tiêu doanh số tháng/quý.', 'Lương cứng cạnh tranh + hoa hồng theo doanh số không giới hạn; phụ cấp xăng xe, điện thoại và công tác phí; đào tạo kỹ năng đàm phán B2B.', 12000000, 25000000, 'FULL_TIME', 3, '2027-01-13', 'APPROVED', 1, '2026-12-04 05:43:22', NULL, '2026-12-04 15:43:23', '2026-12-04 19:11:46'),
(6, 3, 2, 2, 'Chuyên viên Phát triển Thị trường', 'Khảo sát thị trường khu vực phía Nam, xây dựng mạng lưới đại lý và đối tác phân phối mới. Phân tích đối thủ cạnh tranh, đề xuất chính sách bán hàng và phối hợp bộ phận Marketing triển khai các chương trình thúc đẩy doanh thu.', 'Thu nhập hấp dẫn gồm lương cơ bản và thưởng KPI mở rộng điểm bán; BHXH đầy đủ, bảo hiểm sức khỏe bổ sung và du lịch công ty hàng năm.', 15000000, 28000000, 'FULL_TIME', 2, '2027-01-28', 'APPROVED', 0, '2026-12-04 01:43:22', NULL, '2026-12-04 15:43:23', '2026-12-04 15:43:23'),
(7, 3, 2, 3, 'Thực tập sinh Kinh doanh & Tư vấn Khách hàng', 'Hỗ trợ đội ngũ kinh doanh chăm sóc khách hàng tiềm năng qua điện thoại và email, cập nhật dữ liệu lên hệ thống CRM, chuẩn bị tài liệu giới thiệu sản phẩm và tham gia các buổi gặp gỡ khách hàng thực tế cùng mentor.', 'Trợ cấp thực tập hàng tháng + thưởng nóng khi có hợp đồng; xác nhận dấu thực tập và cơ hội trở thành nhân viên chính thức sau 3 tháng.', 4000000, 7000000, 'INTERN', 4, '2027-01-03', 'APPROVED', 0, '2026-12-03 21:43:22', NULL, '2026-12-04 15:43:23', '2026-12-04 15:43:23'),
(8, 4, 3, 2, 'Chuyên viên Digital Marketing (Performance Ads)', 'Lập kế hoạch, cài đặt và tối ưu chiến dịch quảng cáo trả phí trên Google Ads, Meta Ads và TikTok Ads. Theo dõi chỉ số CPA, ROAS, tỷ lệ chuyển đổi và phối hợp đội Content/Design để thử nghiệm A/B nâng cao hiệu quả chiến dịch.', 'Thưởng theo hiệu suất chiến dịch; ngân sách tham gia khóa học chuyên sâu; môi trường agency trẻ trung, đánh giá tăng lương 2 lần/năm.', 15000000, 24000000, 'FULL_TIME', 2, '2027-01-15', 'APPROVED', 0, '2026-12-03 19:43:22', NULL, '2026-12-04 15:43:23', '2026-12-04 15:43:23'),
(9, 4, 3, 1, 'Nhân viên Content Marketing & Social Media', 'Xây dựng kế hoạch nội dung hàng tháng và viết bài cho website chuẩn SEO, Fanpage, TikTok và LinkedIn. Phối hợp quay dựng video ngắn, cập nhật xu hướng mạng xã hội để gia tăng tương tác tự nhiên và độ nhận diện thương hiệu.', 'Lương cứng + thưởng sáng tạo nội dung viral; nghỉ phép năm đầy đủ; team building định kỳ và pantry miễn phí.', 10000000, 16000000, 'FULL_TIME', 2, '2027-01-11', 'APPROVED', 0, '2026-12-03 15:43:22', NULL, '2026-12-04 15:43:23', '2026-12-04 15:43:23'),
(10, 4, 3, 9, 'Cộng tác viên Truyền thông & Viết bài PR', 'Thực hiện viết bài PR báo chí, thông cáo báo chí, bài phân tích chuyên sâu và kịch bản truyền thông theo từng dự án của khách hàng. Làm việc linh hoạt theo tiến độ bàn giao.', 'Thanh toán nhuận bút minh bạch theo bài/dự án; làm việc hoàn toàn trực tuyến; cơ hội hợp tác dài hạn với nhiều nhãn hàng lớn.', 6000000, 10000000, 'FREELANCE', 3, '2027-02-02', 'APPROVED', 0, '2026-12-03 11:43:22', NULL, '2026-12-04 15:43:23', '2026-12-04 15:43:23'),
(11, 5, 4, 1, 'Kế toán Tổng hợp', 'Kiểm tra, hạch toán các nghiệp vụ kinh tế phát sinh, đối chiếu công nợ và quản lý chứng từ kế toán theo quy định. Lập báo cáo thuế định kỳ (GTGT, TNDN, TNCN), báo cáo tài chính tháng/quý/năm và làm việc với cơ quan thuế khi quyết toán.', 'Lương tháng 13 + thưởng quyết toán năm; đóng đầy đủ BHXH/BHYT/BHTN; hỗ trợ ăn trưa và đào tạo cập nhật chính sách thuế mới.', 15000000, 22000000, 'FULL_TIME', 1, '2027-01-21', 'APPROVED', 0, '2026-12-03 09:43:22', NULL, '2026-12-04 15:43:23', '2026-12-04 15:43:23'),
(12, 5, 4, 2, 'Chuyên viên Kiểm toán Nội bộ', 'Đánh giá hệ thống kiểm soát nội bộ, quy trình vận hành và tính tuân thủ tài chính tại các đơn vị thành viên và khách hàng tư vấn. Lập báo cáo phát hiện rủi ro, đề xuất giải pháp khắc phục và theo dõi thực hiện sau kiểm toán.', 'Thu nhập cạnh tranh, thưởng hiệu quả dự án; tài trợ thi chứng chỉ CIA/ACCA; gói bảo hiểm sức khỏe cao cấp.', 20000000, 32000000, 'FULL_TIME', 2, '2027-01-25', 'APPROVED', 0, '2026-12-03 05:43:22', NULL, '2026-12-04 15:43:23', '2026-12-04 15:43:23'),
(13, 3, 5, 3, 'Chuyên viên Tuyển dụng Nhân sự (Talent Acquisition)', 'Tiếp nhận nhu cầu tuyển dụng từ các phòng ban, đăng tin và chủ động tìm kiếm ứng viên trên các kênh tuyển dụng. Sàng lọc hồ sơ, sắp xếp phỏng vấn, đánh giá năng lực ứng viên và hỗ trợ thủ tục tiếp nhận nhân sự mới (onboarding).', 'Lương cố định + thưởng theo số lượng tuyển dụng thành công; lộ trình phát triển lên Trưởng nhóm Tuyển dụng; môi trường thân thiện.', 12000000, 18000000, 'FULL_TIME', 2, '2027-01-17', 'APPROVED', 0, '2026-12-03 01:43:22', NULL, '2026-12-04 15:43:23', '2026-12-04 15:43:23'),
(14, 5, 5, 1, 'Nhân viên Hành chính - Nhân sự (C&B)', 'Thực hiện chấm công, tính lương, thưởng hàng tháng và giải quyết các chế độ BHXH, BHYT, thuế TNCN cho cán bộ nhân viên. Quản lý hợp đồng lao động, hồ sơ nhân sự và điều phối công tác hành chính văn phòng.', 'Làm việc giờ hành chính từ thứ Hai đến thứ Sáu; hưởng đầy đủ chế độ phép năm, BHXH và thưởng các dịp lễ Tết.', 11000000, 16000000, 'FULL_TIME', 1, '2027-01-09', 'APPROVED', 0, '2026-12-02 21:43:22', NULL, '2026-12-04 15:43:23', '2026-12-04 15:43:23'),
(15, 4, 6, 2, 'UI/UX Designer (Web & Mobile App)', 'Nghiên cứu hành vi người dùng, thiết kế wireframe, user flow và giao diện hoàn chỉnh cho website và ứng dụng di động trên Figma. Xây dựng và duy trì Design System nhất quán cùng đội ngũ Product và lập trình viên.', 'MacBook/PC cấu hình cao; tài trợ tài khoản công cụ thiết kế bản quyền; thưởng dự án và môi trường đề cao tính sáng tạo.', 18000000, 30000000, 'FULL_TIME', 2, '2027-01-19', 'APPROVED', 0, '2026-12-02 17:43:22', NULL, '2026-12-04 15:43:23', '2026-12-04 15:43:23'),
(16, 4, 6, 3, 'Nhân viên Thiết kế Đồ họa (Graphic Designer)', 'Thiết kế ấn phẩm truyền thông số (banner, social post, landing visual), bộ nhận diện thương hiệu và tài liệu in ấn (brochure, standee, bao bì) cho các chiến dịch Marketing.', 'Chế độ BHXH đầy đủ; phụ cấp gửi xe, ăn trưa; nghỉ chiều thứ Bảy và Chủ nhật.', 10000000, 16000000, 'FULL_TIME', 2, '2027-01-12', 'APPROVED', 0, '2026-12-02 13:43:22', NULL, '2026-12-04 15:43:23', '2026-12-04 15:43:23'),
(17, 4, 6, 9, 'Video Editor & Motion Graphic', 'Dựng video quảng cáo, video giới thiệu sản phẩm, clip ngắn TikTok/Reels và thiết kế hiệu ứng chuyển động 2D Motion Graphic theo kịch bản từ đội ngũ sáng tạo.', 'Làm việc từ xa linh hoạt thời gian; thanh toán đúng hạn theo hợp đồng; thưởng thêm cho video đạt hiệu quả cao.', 12000000, 20000000, 'CONTRACT', 1, '2027-01-31', 'APPROVED', 0, '2026-12-02 09:43:22', NULL, '2026-12-04 15:43:23', '2026-12-04 15:43:23'),
(18, 6, 7, 1, 'Giảng viên Tiếng Anh Giao tiếp & IELTS', 'Giảng dạy các lớp Tiếng Anh Giao tiếp và luyện thi IELTS theo giáo trình chuẩn của trung tâm. Theo dõi tiến độ học tập, chấm chữa bài tập và tư vấn lộ trình cải thiện kỹ năng cho học viên.', 'Thù lao giảng dạy hấp dẫn theo giờ + thưởng kết quả đầu ra học viên; lịch dạy linh hoạt các ca tối hoặc cuối tuần; cung cấp đầy đủ học liệu.', 15000000, 30000000, 'PART_TIME', 3, '2027-01-18', 'APPROVED', 2, '2026-12-02 05:43:22', NULL, '2026-12-04 15:43:23', '2026-12-04 18:14:29'),
(19, 6, 7, 2, 'Chuyên viên Đào tạo Nội bộ (L&D)', 'Khảo sát nhu cầu đào tạo, xây dựng kế hoạch và thiết kế bài giảng e-learning hoặc trực tiếp cho đội ngũ nhân sự và giáo viên. Tổ chức các chương trình hội nhập, đào tạo kỹ năng mềm và đánh giá hiệu quả sau đào tạo.', 'Môi trường giáo dục chuyên nghiệp; hỗ trợ học bổng khóa học cho nhân viên và người thân; BHXH đầy đủ và lương tháng 13.', 14000000, 22000000, 'FULL_TIME', 1, '2027-01-22', 'APPROVED', 0, '2026-12-02 01:43:22', NULL, '2026-12-04 15:43:23', '2026-12-04 15:43:23'),
(20, 7, 8, 7, 'Kỹ sư Tự động hóa & Điều khiển (PLC)', 'Thiết kế sơ đồ điện điều khiển, lập trình PLC (Siemens, Mitsubishi), màn hình HMI/SCADA và chạy thử nghiệm các dây chuyền tự động hóa tại nhà máy khách hàng. Phối hợp bảo trì và xử lý sự cố kỹ thuật trong quá trình vận hành.', 'Phụ cấp công trình và xe đưa đón; BHXH đầy đủ + bảo hiểm tai nạn 24/7; thưởng hoàn thành dự án và tăng lương theo năng lực.', 18000000, 28000000, 'FULL_TIME', 2, '2027-01-27', 'APPROVED', 0, '2026-12-01 21:43:22', NULL, '2026-12-04 15:43:23', '2026-12-04 15:43:23'),
(21, 7, 8, 4, 'Kỹ sư Quản lý Chất lượng Sản xuất (QA/QC)', 'Xây dựng tiêu chuẩn kiểm tra chất lượng đầu vào (IQC), trong quá trình sản xuất (PQC) và thành phẩm (OQC). Phân tích nguyên nhân lỗi bằng công cụ QC, lập báo cáo 8D và duy trì hệ thống quản lý chất lượng ISO 9001.', 'Hỗ trợ suất ăn ca tại nhà máy; phụ cấp chuyên cần và đi lại; được đào tạo chuyên sâu về tiêu chuẩn ISO và Six Sigma.', 14000000, 22000000, 'FULL_TIME', 2, '2027-01-20', 'APPROVED', 0, '2026-12-01 17:43:22', NULL, '2026-12-04 15:43:23', '2026-12-04 15:43:23'),
(22, 8, 9, 2, 'Trình Dược viên ETC / OTC', 'Giới thiệu thông tin sản phẩm dược phẩm và thực phẩm bảo vệ sức khỏe đến các nhà thuốc, phòng khám và bệnh viện trên địa bàn phụ trách. Chăm sóc khách hàng định kỳ, tiếp nhận đơn hàng và phối hợp triển khai chương trình hội thảo chuyên môn.', 'Lương cơ bản + thưởng doanh số tháng/quý hấp dẫn; phụ cấp xăng xe, điện thoại; được đào tạo kiến thức sản phẩm bài bản bởi đội ngũ Dược sĩ.', 15000000, 26000000, 'FULL_TIME', 4, '2027-01-14', 'APPROVED', 0, '2026-12-01 13:43:22', NULL, '2026-12-04 15:43:23', '2026-12-04 15:43:23'),
(23, 8, 9, 5, 'Dược sĩ Nhà thuốc & Tư vấn Chuyên môn', 'Tư vấn sử dụng thuốc an toàn, hợp lý theo đơn và không kê đơn cho khách hàng tại hệ thống nhà thuốc chuẩn GPP. Kiểm tra hạn dùng, bảo quản thuốc đúng quy định và cập nhật dữ liệu bán hàng trên phần mềm quản lý nhà thuốc.', 'Lương cứng + thưởng doanh số nhà thuốc; hỗ trợ chỗ ở hoặc phụ cấp đi lại; tham gia đầy đủ BHXH và đào tạo cập nhật kiến thức dược lâm sàng.', 10000000, 16000000, 'FULL_TIME', 3, '2027-01-16', 'APPROVED', 0, '2026-12-01 09:43:22', NULL, '2026-12-04 15:43:23', '2026-12-04 15:43:23'),
(24, 9, 10, 8, 'Nhân viên Điều phối Logistics & Xuất nhập khẩu', 'Theo dõi lịch trình vận chuyển container nội địa và quốc tế, kiểm tra bộ chứng từ xuất nhập khẩu (Invoice, Packing List, B/L, C/O) và phối hợp khai báo hải quan điện tử. Xử lý các tình huống phát sinh tại cảng/kho nhằm đảm bảo giao hàng đúng tiến độ.', 'Phụ cấp ăn trưa và điện thoại; thưởng hiệu suất cuối năm; đầy đủ chế độ BHXH và cơ hội thăng tiến lên Điều phối trưởng.', 12000000, 19000000, 'FULL_TIME', 2, '2027-01-24', 'APPROVED', 0, '2026-12-01 05:43:22', NULL, '2026-12-04 15:43:23', '2026-12-04 15:43:23'),
(25, 9, 10, 6, 'Chuyên viên Chăm sóc Khách hàng (Customer Success)', 'Tiếp nhận và giải đáp yêu cầu của khách hàng sử dụng dịch vụ qua tổng đài, email và live chat. Theo dõi chất lượng đơn hàng dịch vụ, xử lý khiếu nại kịp thời và ghi nhận phản hồi để phối hợp các bộ phận nội bộ cải thiện trải nghiệm khách hàng.', 'Môi trường làm việc chuyên nghiệp, điều hòa thoáng mát; thưởng KPI hài lòng khách hàng; đầy đủ BHXH và nghỉ phép năm.', 9000000, 14000000, 'FULL_TIME', 2, '2027-01-10', 'APPROVED', 0, '2026-12-01 01:43:22', NULL, '2026-12-04 15:43:23', '2026-12-04 15:43:23');

-- --------------------------------------------------------

--
-- Cấu trúc bảng cho bảng `job_moderation`
--

CREATE TABLE `job_moderation` (
  `id` bigint(20) UNSIGNED NOT NULL,
  `job_id` bigint(20) UNSIGNED NOT NULL,
  `reviewer_id` bigint(20) UNSIGNED DEFAULT NULL,
  `status` enum('PENDING','APPROVED','REJECTED') NOT NULL DEFAULT 'PENDING',
  `reason` varchar(500) DEFAULT NULL,
  `reviewed_at` datetime DEFAULT NULL,
  `created_at` datetime NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Đang đổ dữ liệu cho bảng `job_moderation`
--

INSERT INTO `job_moderation` (`id`, `job_id`, `reviewer_id`, `status`, `reason`, `reviewed_at`, `created_at`) VALUES
(1, 1, NULL, 'PENDING', NULL, NULL, '2026-12-04 13:57:14'),
(2, 1, 1, 'APPROVED', NULL, '2026-12-04 13:58:07', '2026-12-04 13:58:07'),
(3, 1, NULL, 'PENDING', NULL, NULL, '2026-12-04 14:19:49'),
(4, 1, 1, 'APPROVED', NULL, '2026-12-04 14:20:04', '2026-12-04 14:20:04'),
(6, 1, NULL, 'PENDING', NULL, NULL, '2026-12-04 14:47:18'),
(7, 1, 1, 'APPROVED', NULL, '2026-12-04 14:47:42', '2026-12-04 14:47:42'),
(8, 1, NULL, 'PENDING', NULL, NULL, '2026-12-04 14:51:53'),
(9, 1, 1, 'APPROVED', NULL, '2026-12-04 14:52:09', '2026-12-04 14:52:09'),
(10, 3, 1, 'APPROVED', NULL, '2026-12-04 11:43:22', '2026-12-04 15:43:23'),
(11, 4, 1, 'APPROVED', NULL, '2026-12-04 07:43:22', '2026-12-04 15:43:23'),
(12, 5, 1, 'APPROVED', NULL, '2026-12-04 05:43:22', '2026-12-04 15:43:23'),
(13, 6, 1, 'APPROVED', NULL, '2026-12-04 01:43:22', '2026-12-04 15:43:23'),
(14, 7, 1, 'APPROVED', NULL, '2026-12-03 21:43:22', '2026-12-04 15:43:23'),
(15, 8, 1, 'APPROVED', NULL, '2026-12-03 19:43:22', '2026-12-04 15:43:23'),
(16, 9, 1, 'APPROVED', NULL, '2026-12-03 15:43:22', '2026-12-04 15:43:23'),
(17, 10, 1, 'APPROVED', NULL, '2026-12-03 11:43:22', '2026-12-04 15:43:23'),
(18, 11, 1, 'APPROVED', NULL, '2026-12-03 09:43:22', '2026-12-04 15:43:23'),
(19, 12, 1, 'APPROVED', NULL, '2026-12-03 05:43:22', '2026-12-04 15:43:23'),
(20, 13, 1, 'APPROVED', NULL, '2026-12-03 01:43:22', '2026-12-04 15:43:23'),
(21, 14, 1, 'APPROVED', NULL, '2026-12-02 21:43:22', '2026-12-04 15:43:23'),
(22, 15, 1, 'APPROVED', NULL, '2026-12-02 17:43:22', '2026-12-04 15:43:23'),
(23, 16, 1, 'APPROVED', NULL, '2026-12-02 13:43:22', '2026-12-04 15:43:23'),
(24, 17, 1, 'APPROVED', NULL, '2026-12-02 09:43:22', '2026-12-04 15:43:23'),
(25, 18, 1, 'APPROVED', NULL, '2026-12-02 05:43:22', '2026-12-04 15:43:23'),
(26, 19, 1, 'APPROVED', NULL, '2026-12-02 01:43:22', '2026-12-04 15:43:23'),
(27, 20, 1, 'APPROVED', NULL, '2026-12-01 21:43:22', '2026-12-04 15:43:23'),
(28, 21, 1, 'APPROVED', NULL, '2026-12-01 17:43:22', '2026-12-04 15:43:23'),
(29, 22, 1, 'APPROVED', NULL, '2026-12-01 13:43:22', '2026-12-04 15:43:23'),
(30, 23, 1, 'APPROVED', NULL, '2026-12-01 09:43:22', '2026-12-04 15:43:23'),
(31, 24, 1, 'APPROVED', NULL, '2026-12-01 05:43:22', '2026-12-04 15:43:23'),
(32, 25, 1, 'APPROVED', NULL, '2026-12-01 01:43:22', '2026-12-04 15:43:23'),
(33, 18, 1, 'APPROVED', NULL, '2026-12-04 18:32:26', '2026-12-04 18:32:26');

-- --------------------------------------------------------

--
-- Cấu trúc bảng cho bảng `job_positions`
--

CREATE TABLE `job_positions` (
  `id` bigint(20) UNSIGNED NOT NULL,
  `job_id` bigint(20) UNSIGNED NOT NULL,
  `title` varchar(200) NOT NULL,
  `quantity` smallint(5) UNSIGNED NOT NULL DEFAULT 1,
  `sort_order` smallint(6) NOT NULL DEFAULT 0
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Đang đổ dữ liệu cho bảng `job_positions`
--

INSERT INTO `job_positions` (`id`, `job_id`, `title`, `quantity`, `sort_order`) VALUES
(4, 1, 'Frontend', 2, 0),
(5, 1, 'Backend', 2, 0),
(6, 3, 'Frontend Developer (React/TypeScript)', 2, 0),
(7, 4, 'Manual QA / API Tester', 2, 0),
(8, 5, 'Chuyên viên Kinh doanh B2B', 3, 0),
(9, 6, 'Business Development Executive', 2, 0),
(10, 7, 'Thực tập sinh Kinh doanh', 4, 0),
(11, 8, 'Performance Marketing Specialist', 2, 0),
(12, 9, 'Content & Social Executive', 2, 0),
(13, 10, 'Cộng tác viên PR & Biên tập', 3, 0),
(14, 11, 'Kế toán Tổng hợp', 1, 0),
(15, 12, 'Internal Auditor', 2, 0),
(16, 13, 'Talent Acquisition Specialist', 2, 0),
(17, 14, 'Chuyên viên C&B / Hành chính Nhân sự', 1, 0),
(18, 15, 'Product UI/UX Designer', 2, 0),
(19, 16, 'Graphic Designer', 2, 0),
(20, 17, 'Video Editor & Motion Designer', 1, 0),
(21, 18, 'Giảng viên IELTS', 2, 0),
(22, 18, 'Giảng viên Tiếng Anh Giao tiếp', 1, 1),
(23, 19, 'Learning & Development Specialist', 1, 0),
(24, 20, 'Kỹ sư Lập trình PLC / Tự động hóa', 2, 0),
(25, 21, 'Kỹ sư QA/QC Sản xuất', 2, 0),
(26, 22, 'Trình Dược viên OTC', 2, 0),
(27, 22, 'Trình Dược viên ETC', 2, 1),
(28, 23, 'Dược sĩ Tư vấn Nhà thuốc', 3, 0),
(29, 24, 'Logistics & XNK Coordinator', 2, 0),
(30, 25, 'Customer Success Executive', 2, 0);

-- --------------------------------------------------------

--
-- Cấu trúc bảng cho bảng `job_reports`
--

CREATE TABLE `job_reports` (
  `id` bigint(20) UNSIGNED NOT NULL,
  `job_id` bigint(20) UNSIGNED NOT NULL,
  `reporter_id` bigint(20) UNSIGNED DEFAULT NULL,
  `reason` varchar(500) NOT NULL,
  `status` enum('OPEN','RESOLVED','DISMISSED') NOT NULL DEFAULT 'OPEN',
  `handled_by` bigint(20) UNSIGNED DEFAULT NULL,
  `handled_at` datetime DEFAULT NULL,
  `created_at` datetime NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Đang đổ dữ liệu cho bảng `job_reports`
--

INSERT INTO `job_reports` (`id`, `job_id`, `reporter_id`, `reason`, `status`, `handled_by`, `handled_at`, `created_at`) VALUES
(1, 18, 2, 'thông tin không đúng sự thật!', 'DISMISSED', 1, '2026-12-04 18:32:45', '2026-12-04 18:31:45');

-- --------------------------------------------------------

--
-- Cấu trúc bảng cho bảng `job_requirements`
--

CREATE TABLE `job_requirements` (
  `id` bigint(20) UNSIGNED NOT NULL,
  `job_id` bigint(20) UNSIGNED NOT NULL,
  `position_id` bigint(20) UNSIGNED DEFAULT NULL,
  `type` enum('SKILL','EXPERIENCE','DEGREE','LANGUAGE','OTHER') NOT NULL,
  `content` varchar(500) NOT NULL,
  `is_required` tinyint(1) NOT NULL DEFAULT 1,
  `sort_order` smallint(6) NOT NULL DEFAULT 0
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Đang đổ dữ liệu cho bảng `job_requirements`
--

INSERT INTO `job_requirements` (`id`, `job_id`, `position_id`, `type`, `content`, `is_required`, `sort_order`) VALUES
(3, 1, NULL, 'DEGREE', 'Giỏi - Xuất sắc', 1, 0),
(4, 1, NULL, 'LANGUAGE', 'Chứng chỉ TOEIC 550 đổ lên', 1, 0),
(5, 3, NULL, 'SKILL', 'Thành thạo ReactJS, TypeScript, HTML5/CSS3 và RESTful API', 1, 0),
(6, 3, NULL, 'EXPERIENCE', 'Từ 1.5 năm kinh nghiệm phát triển ứng dụng web Frontend', 1, 1),
(7, 3, NULL, 'SKILL', 'Quen thuộc Git, tối ưu bundle và responsive design', 1, 2),
(8, 3, NULL, 'LANGUAGE', 'Đọc hiểu tài liệu kỹ thuật tiếng Anh tốt', 0, 3),
(9, 4, NULL, 'EXPERIENCE', 'Tối thiểu 1 năm kinh nghiệm kiểm thử phần mềm Web hoặc Mobile', 1, 0),
(10, 4, NULL, 'SKILL', 'Sử dụng thành thạo Postman, SQL cơ bản để kiểm tra dữ liệu', 1, 1),
(11, 4, NULL, 'DEGREE', 'Tốt nghiệp Cao đẳng/Đại học chuyên ngành CNTT hoặc tương đương', 1, 2),
(12, 4, NULL, 'OTHER', 'Cẩn thận, tư duy phản biện tốt và chủ động trong công việc từ xa', 0, 3),
(13, 5, NULL, 'EXPERIENCE', 'Có từ 1 năm kinh nghiệm bán hàng B2B hoặc tư vấn giải pháp doanh nghiệp', 1, 0),
(14, 5, NULL, 'SKILL', 'Kỹ năng giao tiếp, thuyết trình, đàm phán và quản lý CRM tốt', 1, 1),
(15, 5, NULL, 'DEGREE', 'Tốt nghiệp Cao đẳng/Đại học khối Kinh tế, Quản trị kinh doanh', 0, 2),
(16, 6, NULL, 'EXPERIENCE', 'Tối thiểu 2 năm kinh nghiệm phát triển thị trường hoặc kênh đại lý', 1, 0),
(17, 6, NULL, 'SKILL', 'Phân tích số liệu bán hàng, lập kế hoạch mở rộng địa bàn', 1, 1),
(18, 6, NULL, 'OTHER', 'Sẵn sàng đi công tác tỉnh khi có kế hoạch triển khai thị trường', 1, 2),
(19, 7, NULL, 'DEGREE', 'Sinh viên năm cuối hoặc mới tốt nghiệp các ngành Kinh tế, Thương mại', 1, 0),
(20, 7, NULL, 'SKILL', 'Giọng nói rõ ràng, tự tin giao tiếp và sử dụng tốt tin học văn phòng', 1, 1),
(21, 7, NULL, 'OTHER', 'Tham gia làm việc tối thiểu 4 ngày/tuần trong 3 tháng', 1, 2),
(22, 8, NULL, 'EXPERIENCE', 'Từ 1.5 năm kinh nghiệm chạy quảng cáo đa kênh với ngân sách thực tế', 1, 0),
(23, 8, NULL, 'SKILL', 'Thành thạo Google Analytics 4, Meta Business Suite, Google Tag Manager', 1, 1),
(24, 8, NULL, 'SKILL', 'Tư duy phân tích số liệu và tối ưu phễu chuyển đổi', 1, 2),
(25, 9, NULL, 'EXPERIENCE', 'Có ít nhất 1 năm kinh nghiệm viết content đa kênh hoặc quản trị fanpage', 1, 0),
(26, 9, NULL, 'SKILL', 'Nắm vững kỹ thuật viết bài chuẩn SEO, lập lịch nội dung và kịch bản video ngắn', 1, 1),
(27, 9, NULL, 'OTHER', 'Có portfolio các bài viết hoặc kênh đã từng triển khai', 0, 2),
(28, 10, NULL, 'SKILL', 'Khả năng hành văn mạch lạc, chuẩn tiếng Việt và biên tập bài PR báo chí', 1, 0),
(29, 10, NULL, 'EXPERIENCE', 'Đã có sản phẩm bài viết đăng tải trên báo điện tử hoặc blog chuyên ngành', 1, 1),
(30, 10, NULL, 'OTHER', 'Đảm bảo đúng deadline cam kết theo từng brief', 1, 2),
(31, 11, NULL, 'DEGREE', 'Tốt nghiệp Đại học chuyên ngành Kế toán, Kiểm toán hoặc Tài chính', 1, 0),
(32, 11, NULL, 'EXPERIENCE', 'Tối thiểu 2 năm kinh nghiệm tại vị trí Kế toán tổng hợp', 1, 1),
(33, 11, NULL, 'SKILL', 'Thành thạo phần mềm MISA, Excel nâng cao và quy định pháp luật thuế hiện hành', 1, 2),
(34, 12, NULL, 'EXPERIENCE', 'Từ 2 năm kinh nghiệm kiểm toán độc lập hoặc kiểm toán nội bộ', 1, 0),
(35, 12, NULL, 'DEGREE', 'Tốt nghiệp Đại học chuyên ngành Kiểm toán, Kế toán, Tài chính', 1, 1),
(36, 12, NULL, 'LANGUAGE', 'Tiếng Anh đọc hiểu báo cáo tài chính và giao tiếp công việc khá', 1, 2),
(37, 12, NULL, 'OTHER', 'Ưu tiên ứng viên có chứng chỉ ACCA, CPA hoặc CIA', 0, 3),
(38, 13, NULL, 'EXPERIENCE', 'Từ 1 năm kinh nghiệm tuyển dụng khối văn phòng hoặc kinh doanh', 1, 0),
(39, 13, NULL, 'SKILL', 'Kỹ năng phỏng vấn đánh giá ứng viên, employer branding và quản lý nguồn ứng viên', 1, 1),
(40, 13, NULL, 'DEGREE', 'Tốt nghiệp Đại học ngành Quản trị Nhân lực, Kinh tế hoặc liên quan', 0, 2),
(41, 14, NULL, 'EXPERIENCE', 'Tối thiểu 1 năm kinh nghiệm làm C&B hoặc Hành chính - Nhân sự tổng hợp', 1, 0),
(42, 14, NULL, 'SKILL', 'Am hiểu Luật Lao động, BHXH và thành thạo Excel xử lý bảng lương', 1, 1),
(43, 14, NULL, 'OTHER', 'Cẩn trọng, bảo mật thông tin và khả năng sắp xếp công việc khoa học', 1, 2),
(44, 15, NULL, 'SKILL', 'Thành thạo Figma (Auto Layout, Components, Prototyping) và tư duy Design System', 1, 0),
(45, 15, NULL, 'EXPERIENCE', 'Từ 1.5 năm kinh nghiệm thiết kế sản phẩm Web/Mobile thực tế', 1, 1),
(46, 15, NULL, 'OTHER', 'Có Portfolio thể hiện rõ quy trình giải quyết vấn đề UX và sản phẩm hoàn thiện', 1, 2),
(47, 16, NULL, 'SKILL', 'Sử dụng thành thạo Adobe Photoshop, Illustrator; biết InDesign là lợi thế', 1, 0),
(48, 16, NULL, 'EXPERIENCE', 'Ít nhất 1 năm kinh nghiệm thiết kế đồ họa 2D/branding', 1, 1),
(49, 16, NULL, 'OTHER', 'Gu thẩm mỹ hiện đại, bắt kịp xu hướng thị giác và gửi kèm Portfolio', 1, 2),
(50, 17, NULL, 'SKILL', 'Thành thạo Adobe Premiere Pro, After Effects và xử lý âm thanh cơ bản', 1, 0),
(51, 17, NULL, 'EXPERIENCE', 'Có sản phẩm dựng video/motion graphic thực tế trong portfolio', 1, 1),
(52, 17, NULL, 'OTHER', 'Tư duy nhịp điệu tốt, chủ động giao tiếp tiến độ online', 0, 2),
(53, 18, NULL, 'DEGREE', 'Sở hữu chứng chỉ IELTS 7.5+ (hoặc tương đương) và bằng Sư phạm/Ngôn ngữ Anh/TESOL', 1, 0),
(54, 18, NULL, 'EXPERIENCE', 'Có tối thiểu 1 năm kinh nghiệm giảng dạy Tiếng Anh hoặc luyện thi IELTS', 1, 1),
(55, 18, NULL, 'SKILL', 'Kỹ năng truyền đạt cuốn hút, tạo động lực và quản lý lớp học hiệu quả', 1, 2),
(56, 19, NULL, 'EXPERIENCE', 'Từ 1.5 năm kinh nghiệm trong lĩnh vực Đào tạo (L&D) hoặc Phát triển nhân lực', 1, 0),
(57, 19, NULL, 'SKILL', 'Kỹ năng đứng lớp, thiết kế slide/e-learning và đánh giá khung năng lực', 1, 1),
(58, 19, NULL, 'LANGUAGE', 'Tiếng Anh giao tiếp và đọc tài liệu đào tạo tốt', 0, 2),
(59, 20, NULL, 'DEGREE', 'Tốt nghiệp Đại học chuyên ngành Tự động hóa, Cơ điện tử hoặc Kỹ thuật Điện', 1, 0),
(60, 20, NULL, 'EXPERIENCE', 'Từ 2 năm kinh nghiệm lập trình PLC Siemens/Mitsubishi và thiết kế tủ điện', 1, 1),
(61, 20, NULL, 'SKILL', 'Đọc hiểu bản vẽ kỹ thuật AutoCAD Electrical và giao tiếp với hệ thống cảm biến công nghiệp', 1, 2),
(62, 21, NULL, 'DEGREE', 'Tốt nghiệp Cao đẳng/Đại học ngành Cơ khí, Kỹ thuật Công nghiệp hoặc tương đương', 1, 0),
(63, 21, NULL, 'EXPERIENCE', 'Tối thiểu 1.5 năm kinh nghiệm QA/QC tại nhà máy sản xuất', 1, 1),
(64, 21, NULL, 'SKILL', 'Am hiểu ISO 9001, sử dụng thành thạo dụng cụ đo kiểm cơ khí và 7 công cụ QC', 1, 2),
(65, 22, NULL, 'DEGREE', 'Tốt nghiệp Trung cấp/Cao đẳng/Đại học ngành Y, Dược hoặc Kinh tế có kinh nghiệm ngành Dược', 1, 0),
(66, 22, NULL, 'EXPERIENCE', 'Ưu tiên ứng viên có từ 1 năm kinh nghiệm trình dược viên địa bàn', 0, 1),
(67, 22, NULL, 'SKILL', 'Kỹ năng giao tiếp khéo léo, trung thực và chịu được áp lực doanh số', 1, 2),
(68, 23, NULL, 'DEGREE', 'Tốt nghiệp Cao đẳng hoặc Đại học Dược', 1, 0),
(69, 23, NULL, 'SKILL', 'Nắm vững kiến thức dược lý, cắt liều tư vấn và quy chuẩn thực hành tốt nhà thuốc GPP', 1, 1),
(70, 23, NULL, 'OTHER', 'Tận tâm, giao tiếp nhẹ nhàng và tinh thần phục vụ khách hàng tốt', 1, 2),
(71, 24, NULL, 'DEGREE', 'Tốt nghiệp Cao đẳng/Đại học chuyên ngành Logistics, Kinh doanh quốc tế hoặc Ngoại thương', 1, 0),
(72, 24, NULL, 'EXPERIENCE', 'Từ 1 năm kinh nghiệm chứng từ XNK hoặc điều phối vận tải', 1, 1),
(73, 24, NULL, 'LANGUAGE', 'Tiếng Anh đọc hiểu chứng từ thương mại và giao tiếp email tốt', 1, 2),
(74, 25, NULL, 'EXPERIENCE', 'Ưu tiên ứng viên có từ 6 tháng kinh nghiệm CSKH hoặc hỗ trợ dịch vụ', 0, 0),
(75, 25, NULL, 'SKILL', 'Kỹ năng lắng nghe, xử lý tình huống khéo léo và đánh máy nhanh', 1, 1),
(76, 25, NULL, 'OTHER', 'Kiên nhẫn, thái độ tích cực và sẵn sàng hỗ trợ khách hàng', 1, 2),
(79, 1, 5, 'EXPERIENCE', 'Có 2 năm kinh nghiệm ở lĩnh vực Backend', 1, 0);

-- --------------------------------------------------------

--
-- Cấu trúc bảng cho bảng `locations`
--

CREATE TABLE `locations` (
  `id` int(10) UNSIGNED NOT NULL,
  `name` varchar(120) NOT NULL,
  `slug` varchar(140) NOT NULL,
  `is_active` tinyint(1) NOT NULL DEFAULT 1
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Đang đổ dữ liệu cho bảng `locations`
--

INSERT INTO `locations` (`id`, `name`, `slug`, `is_active`) VALUES
(1, 'Hà Nội', 'ha-noi', 1),
(2, 'TP. Hồ Chí Minh', 'tp-ho-chi-minh', 1),
(3, 'Đà Nẵng', 'da-nang', 1),
(4, 'Hải Phòng', 'hai-phong', 1),
(5, 'Cần Thơ', 'can-tho', 1),
(6, 'Huế', 'hue', 1),
(7, 'Bình Dương', 'binh-duong', 1),
(8, 'Đồng Nai', 'dong-nai', 1),
(9, 'Remote', 'remote', 1),
(10, 'Khác', 'khac', 1);

-- --------------------------------------------------------

--
-- Cấu trúc bảng cho bảng `login_attempts`
--

CREATE TABLE `login_attempts` (
  `id` bigint(20) UNSIGNED NOT NULL,
  `email` varchar(255) NOT NULL,
  `user_id` bigint(20) UNSIGNED DEFAULT NULL,
  `ip_address` varchar(45) DEFAULT NULL,
  `is_success` tinyint(1) NOT NULL,
  `created_at` datetime NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Đang đổ dữ liệu cho bảng `login_attempts`
--

INSERT INTO `login_attempts` (`id`, `email`, `user_id`, `ip_address`, `is_success`, `created_at`) VALUES
(1, 'admin@example.com', 1, '127.0.0.1', 1, '2026-12-04 13:42:50'),
(2, 'candidate@example.com', NULL, '127.0.0.1', 0, '2026-12-04 13:44:47'),
(3, 'recruiter@example.com', NULL, '127.0.0.1', 0, '2026-12-04 13:44:51'),
(4, 'toanho2010@gmail.com', 2, '127.0.0.1', 1, '2026-12-04 13:45:29'),
(5, 'ht6744937@gmail.com', 3, '127.0.0.1', 1, '2026-12-04 13:51:36'),
(6, 'admin@example.com', 1, '127.0.0.1', 1, '2026-12-04 13:57:28'),
(7, 'ht6744937@gmail.com', 3, '127.0.0.1', 1, '2026-12-04 13:58:53'),
(8, 'toanho2010@gmail.com', 2, '127.0.0.1', 1, '2026-12-04 13:59:52'),
(9, 'ht6744937@gmail.com', 3, '127.0.0.1', 1, '2026-12-04 14:01:55'),
(10, 'toanho2010@gmail.com', 2, '127.0.0.1', 1, '2026-12-04 14:03:58'),
(11, 'ht6744937@gmail.com', 3, '127.0.0.1', 1, '2026-12-04 14:05:20'),
(12, 'toanho2010@gmail.com', 2, '127.0.0.1', 1, '2026-12-04 14:05:53'),
(13, 'ht6744937@gmail.com', 3, '127.0.0.1', 1, '2026-12-04 14:19:23'),
(14, 'admin@example.com', 1, '127.0.0.1', 1, '2026-12-04 14:19:55'),
(15, 'ht6744937@gmail.com', 3, '127.0.0.1', 1, '2026-12-04 14:20:07'),
(16, 'toanho2010@gmail.com', 2, '127.0.0.1', 1, '2026-12-04 14:22:25'),
(17, 'admin@example.com', 1, '127.0.0.1', 1, '2026-12-04 14:23:26'),
(18, 'toanho2010@gmail.com', 2, '127.0.0.1', 1, '2026-12-04 14:35:14'),
(19, 'ht6744937@gmail.com', 3, '127.0.0.1', 1, '2026-12-04 14:35:40'),
(20, 'toanho2010@gmail.com', 2, '127.0.0.1', 1, '2026-12-04 14:37:20'),
(21, 'toanho2010@gmail.com', 2, '127.0.0.1', 1, '2026-12-04 14:37:37'),
(22, 'toanho2010@gmail.com', 2, '127.0.0.1', 1, '2026-12-04 14:37:49'),
(23, 'admin@example.com', 1, '127.0.0.1', 1, '2026-12-04 14:39:17'),
(24, 'ht6744937@gmail.com', 3, '127.0.0.1', 1, '2026-12-04 14:44:21'),
(25, 'admin@example.com', 1, '127.0.0.1', 1, '2026-12-04 14:47:29'),
(26, 'ht6744937@gmail.com', 3, '127.0.0.1', 1, '2026-12-04 14:47:46'),
(27, 'admin@example.com', 1, '127.0.0.1', 1, '2026-12-04 14:52:00'),
(28, 'ht6744937@gmail.com', 3, '127.0.0.1', 1, '2026-12-04 14:52:15'),
(29, 'admin@example.com', 1, '127.0.0.1', 1, '2026-12-04 14:52:58'),
(30, 'admin@example.com', 1, '127.0.0.1', 1, '2026-12-04 14:59:38'),
(31, 'ht6744937@gmail.com', 3, '127.0.0.1', 1, '2026-12-04 15:00:02'),
(32, 'toanho2010@gmail.com', 2, '127.0.0.1', 1, '2026-12-04 15:00:23'),
(33, 'toanho2010@gmail.com', 2, '127.0.0.1', 1, '2026-12-04 15:34:01'),
(34, 'ht6744937@gmail.com', 3, '127.0.0.1', 1, '2026-12-04 15:44:33'),
(35, 'admin@example.com', 1, '127.0.0.1', 1, '2026-12-04 15:44:45'),
(36, 'admin@example.com', 1, '127.0.0.1', 1, '2026-12-04 16:18:22'),
(37, 'toanho2010@gmail.com', 2, '127.0.0.1', 1, '2026-12-04 16:19:56'),
(38, 'ht6744937@gmail.com', 3, '127.0.0.1', 1, '2026-12-04 16:30:05'),
(39, 'admin@example.com', 1, '127.0.0.1', 1, '2026-12-04 16:30:29'),
(40, 'toanho2010@gmail.com', 2, '127.0.0.1', 1, '2026-12-04 16:30:45'),
(41, 'toanho2010@gmail.com', 2, '127.0.0.1', 1, '2026-12-04 16:47:50'),
(42, 'toanho2010@gmail.com', 2, '127.0.0.1', 1, '2026-12-04 16:48:22'),
(43, 'toanho2010@gmail.com', 2, '127.0.0.1', 1, '2026-12-04 16:48:31'),
(44, 'admin@example.com', 1, '127.0.0.1', 1, '2026-12-04 16:48:38'),
(45, 'ht6744937@gmail.com', 3, '127.0.0.1', 1, '2026-12-04 16:49:34'),
(46, 'toanho2010@gmail.com', 2, '127.0.0.1', 1, '2026-12-04 16:50:19'),
(47, 'ht6744937@gmail.com', 3, '127.0.0.1', 1, '2026-12-04 16:53:35'),
(48, 'admin@example.com', 1, '127.0.0.1', 1, '2026-12-04 16:55:31'),
(49, 'toanho2010@gmail.com', 2, '127.0.0.1', 1, '2026-12-04 16:55:41'),
(50, 'admin@example.com', 1, '127.0.0.1', 1, '2026-12-04 18:31:50'),
(51, 'ht6744937@gmail.com', 3, '127.0.0.1', 1, '2026-12-04 18:33:03'),
(52, 'ht6744937@gmail.com', 3, '127.0.0.1', 1, '2026-12-04 19:02:30'),
(53, 'admin@example.com', 1, '127.0.0.1', 1, '2026-12-04 19:04:05'),
(54, 'toanho2010@gmail.com', 2, '127.0.0.1', 1, '2026-12-04 19:11:15'),
(55, 'ht6744937@gmail.com', 3, '127.0.0.1', 1, '2026-12-04 19:12:06'),
(56, 'toanho2010@gmail.com', 2, '127.0.0.1', 1, '2026-12-04 19:12:56'),
(57, 'admin@example.com', 1, '127.0.0.1', 1, '2026-12-04 19:28:12'),
(58, 'ht6744937@gmail.com', 3, '127.0.0.1', 1, '2026-12-04 19:28:40'),
(59, 'toanho2010@gmail.com', 2, '127.0.0.1', 1, '2026-12-04 19:28:51');

-- --------------------------------------------------------

--
-- Cấu trúc bảng cho bảng `notifications`
--

CREATE TABLE `notifications` (
  `id` bigint(20) UNSIGNED NOT NULL,
  `user_id` bigint(20) UNSIGNED NOT NULL,
  `type` enum('APPLICATION_STATUS','NEW_APPLICATION','APPLICATION_PENDING','JOB_EXPIRING','JOB_APPROVED','JOB_REJECTED','SYSTEM') NOT NULL,
  `title` varchar(200) NOT NULL,
  `content` varchar(1000) DEFAULT NULL,
  `ref_type` varchar(30) DEFAULT NULL,
  `ref_id` bigint(20) UNSIGNED DEFAULT NULL,
  `is_read` tinyint(1) NOT NULL DEFAULT 0,
  `created_at` datetime NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Đang đổ dữ liệu cho bảng `notifications`
--

INSERT INTO `notifications` (`id`, `user_id`, `type`, `title`, `content`, `ref_type`, `ref_id`, `is_read`, `created_at`) VALUES
(1, 1, 'SYSTEM', 'Tin mới chờ duyệt: Lập trình viên Backend Python', 'Trách nhiệm hữu hạn Trần Minh Trí vừa gửi tin tuyển dụng \'Lập trình viên Backend Python\' chờ phê duyệt.', 'JOB', 1, 1, '2026-12-04 13:57:14'),
(2, 3, 'JOB_APPROVED', 'Tin tuyển dụng đã được duyệt: Lập trình viên Backend Python', 'Tin \'Lập trình viên Backend Python\' đã được Admin phê duyệt và hiển thị công khai.', 'JOB', 1, 1, '2026-12-04 13:58:07'),
(3, 3, 'JOB_EXPIRING', 'Tin tuyển dụng sắp hết hạn: Lập trình viên Backend Python', 'Tin \'Lập trình viên Backend Python\' sẽ hết hạn sau 1 ngày (05/12/2026). Hãy gia hạn hoặc xử lý hồ sơ.', 'JOB', 1, 1, '2026-12-04 13:58:54'),
(4, 3, 'NEW_APPLICATION', 'Hồ sơ mới: Lập trình viên Backend Python', 'Ứng viên Hồ Anh Toàn vừa ứng tuyển vào vị trí \'Lập trình viên Backend Python\'.', 'APPLICATION', 1, 1, '2026-12-04 14:00:39'),
(5, 2, 'APPLICATION_STATUS', 'Hồ sơ của bạn đã được xem: Lập trình viên Backend Python', 'Trách nhiệm hữu hạn Trần Minh Trí đã xem hồ sơ ứng tuyển của bạn cho vị trí \'Lập trình viên Backend Python\'.', 'APPLICATION', 1, 1, '2026-12-04 14:02:24'),
(6, 2, 'APPLICATION_STATUS', 'Cập nhật trạng thái hồ sơ: Mời phỏng vấn', 'Trách nhiệm hữu hạn Trần Minh Trí đã cập nhật trạng thái đơn \'Lập trình viên Backend Python\' sang: Mời phỏng vấn. Ghi chú: Mời ứng viên tới 123 Nguyễn Văn Linh để tiếp tục phỏng vấn về công việc. Xin cảm ơn', 'APPLICATION', 1, 1, '2026-12-04 14:03:45'),
(7, 2, 'APPLICATION_STATUS', 'Cập nhật trạng thái hồ sơ: Trúng tuyển', 'Trách nhiệm hữu hạn Trần Minh Trí đã cập nhật trạng thái đơn \'Lập trình viên Backend Python\' sang: Trúng tuyển. Ghi chú: Congratulations', 'APPLICATION', 1, 1, '2026-12-04 14:05:41'),
(8, 1, 'SYSTEM', 'Tin chờ duyệt lại: Lập trình viên Backend Python', 'Tin tuyển dụng \'Lập trình viên Backend Python\' vừa được cập nhật và gửi duyệt lại.', 'JOB', 1, 1, '2026-12-04 14:19:49'),
(9, 3, 'JOB_APPROVED', 'Tin tuyển dụng đã được duyệt: Lập trình viên Backend Python', 'Tin \'Lập trình viên Backend Python\' đã được Admin phê duyệt và hiển thị công khai.', 'JOB', 1, 1, '2026-12-04 14:20:04'),
(10, 1, 'SYSTEM', 'Tin mới chờ duyệt: dấdadadsadasda', 'Trách nhiệm hữu hạn Trần Minh Trí vừa gửi tin tuyển dụng \'dấdadadsadasda\' chờ phê duyệt.', 'JOB', 2, 1, '2026-12-04 14:44:35'),
(11, 1, 'SYSTEM', 'Tin chờ duyệt lại: Lập trình viên Python', 'Tin tuyển dụng \'Lập trình viên Python\' vừa được cập nhật và gửi duyệt lại.', 'JOB', 1, 1, '2026-12-04 14:47:18'),
(12, 3, 'JOB_APPROVED', 'Tin tuyển dụng đã được duyệt: Lập trình viên Python', 'Tin \'Lập trình viên Python\' đã được Admin phê duyệt và hiển thị công khai.', 'JOB', 1, 1, '2026-12-04 14:47:42'),
(13, 1, 'SYSTEM', 'Tin chờ duyệt lại: Lập trình viên Python', 'Tin tuyển dụng \'Lập trình viên Python\' vừa được cập nhật và gửi duyệt lại.', 'JOB', 1, 1, '2026-12-04 14:51:53'),
(14, 3, 'JOB_APPROVED', 'Tin tuyển dụng đã được duyệt: Lập trình viên Python', 'Tin \'Lập trình viên Python\' đã được Admin phê duyệt và hiển thị công khai.', 'JOB', 1, 1, '2026-12-04 14:52:09'),
(15, 1, 'SYSTEM', 'Báo cáo vi phạm mới: Giảng viên Tiếng Anh Giao tiếp & IELTS', 'Hồ Anh Toàn báo cáo tin \'Giảng viên Tiếng Anh Giao tiếp & IELTS\' vi phạm: thông tin không đúng sự thật!', 'JOB', 18, 1, '2026-12-04 18:31:45'),
(16, 8, 'JOB_APPROVED', 'Tin tuyển dụng đã được duyệt: Giảng viên Tiếng Anh Giao tiếp & IELTS', 'Tin \'Giảng viên Tiếng Anh Giao tiếp & IELTS\' đã được Admin phê duyệt và hiển thị công khai.', 'JOB', 18, 0, '2026-12-04 18:32:26');

-- --------------------------------------------------------

--
-- Cấu trúc bảng cho bảng `password_reset_tokens`
--

CREATE TABLE `password_reset_tokens` (
  `id` bigint(20) UNSIGNED NOT NULL,
  `user_id` bigint(20) UNSIGNED NOT NULL,
  `token_hash` char(64) NOT NULL,
  `expires_at` datetime NOT NULL,
  `used_at` datetime DEFAULT NULL,
  `created_at` datetime NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Đang đổ dữ liệu cho bảng `password_reset_tokens`
--

INSERT INTO `password_reset_tokens` (`id`, `user_id`, `token_hash`, `expires_at`, `used_at`, `created_at`) VALUES
(1, 3, 'af43dd5619cc4130201c9252738240bb70d7d1b755421be94d9c19c298ba3802', '2026-12-04 16:23:55', NULL, '2026-12-04 15:53:55'),
(2, 2, '46b162711e7019f999ed0fd56086a1f3cd6295568ae18187decbbf119f3ecb8f', '2026-12-04 17:18:01', NULL, '2026-12-04 16:48:01');

-- --------------------------------------------------------

--
-- Cấu trúc bảng cho bảng `refresh_tokens`
--

CREATE TABLE `refresh_tokens` (
  `id` bigint(20) UNSIGNED NOT NULL,
  `user_id` bigint(20) UNSIGNED NOT NULL,
  `token_hash` char(64) NOT NULL,
  `user_agent` varchar(255) DEFAULT NULL,
  `ip_address` varchar(45) DEFAULT NULL,
  `expires_at` datetime NOT NULL,
  `revoked_at` datetime DEFAULT NULL,
  `created_at` datetime NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Đang đổ dữ liệu cho bảng `refresh_tokens`
--

INSERT INTO `refresh_tokens` (`id`, `user_id`, `token_hash`, `user_agent`, `ip_address`, `expires_at`, `revoked_at`, `created_at`) VALUES
(1, 1, '46c52403ebe79f86b32755d685c7ddfdee9284ff7b9dbed9e40fe2b6c26bc1e7', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36', '127.0.0.1', '2026-12-11 13:42:51', '2026-12-04 13:44:43', '2026-12-04 13:42:51'),
(2, 2, 'd4553f1bd29c051545fe8c416154034c5bcce2b0bc67429ce7c93d466d7a81e3', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36', '127.0.0.1', '2026-12-11 13:45:29', '2026-12-04 13:49:56', '2026-12-04 13:45:29'),
(3, 3, '6b40019bb8a8f03c4f59b169f775d3960082882b1dd54dab81ed14e05127281f', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36', '127.0.0.1', '2026-12-11 13:51:36', '2026-12-04 13:57:26', '2026-12-04 13:51:36'),
(4, 1, '12d2d4e1e383589def5dac21839ee5e67837c5a952b5703352893790f08e4ca2', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36', '127.0.0.1', '2026-12-11 13:57:28', '2026-12-04 13:58:48', '2026-12-04 13:57:28'),
(5, 3, '2d4c91d89ce9b13ab856f505f23f534f7ffee01017fe93060c2182fb25b34b7b', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36', '127.0.0.1', '2026-12-11 13:58:53', '2026-12-04 13:59:49', '2026-12-04 13:58:53'),
(6, 2, '801e149ae2006d3c65b600946dfced2880479664ed91652c4fcbbc16580994b8', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36', '127.0.0.1', '2026-12-11 13:59:52', '2026-12-04 14:01:50', '2026-12-04 13:59:52'),
(7, 3, '1e2d45fe0c24290cc87407bd34c8aeb1b77a0d4dbe6457905760be3d4a72128f', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36', '127.0.0.1', '2026-12-11 14:01:55', '2026-12-04 14:03:55', '2026-12-04 14:01:55'),
(8, 2, '38f9df68cdf23579b4e793afd12c4ddbfd0c5c16372aa3a2a8ed09d980fc192c', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36', '127.0.0.1', '2026-12-11 14:03:58', '2026-12-04 14:04:43', '2026-12-04 14:03:58'),
(9, 3, '769a77aaf9bc9a8ca14ca4d0d6c1715f2c6fdb9f0b35ff3c0826eb9e6a7ba36b', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36', '127.0.0.1', '2026-12-11 14:05:20', '2026-12-04 14:05:49', '2026-12-04 14:05:20'),
(10, 2, 'f956da84a7f3713fdd7e04fd2310ce0d8dfb0ae9b53df6c0acdc23a16a755365', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36', '127.0.0.1', '2026-12-11 14:05:53', '2026-12-04 14:07:15', '2026-12-04 14:05:53'),
(11, 3, '50ab91380520470ae20a7834f7886f9f9fc6034b6bddd4a9a20d42802ecd7c89', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36', '127.0.0.1', '2026-12-11 14:19:23', '2026-12-04 14:19:54', '2026-12-04 14:19:23'),
(12, 1, '842885048d479b79c6d454597438c2f161110ec8241afb365081bafc503c3053', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36', '127.0.0.1', '2026-12-11 14:19:55', '2026-12-04 14:20:05', '2026-12-04 14:19:55'),
(13, 3, '241df138a7dfa3caf417207556c75d2468db27c9b92024463e6c9aab95c126fa', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36', '127.0.0.1', '2026-12-11 14:20:07', '2026-12-04 14:21:16', '2026-12-04 14:20:07'),
(14, 2, '29b7c65336c8659b3ad3226a392037f4f4546460d234c0a0f504761d61edba10', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36', '127.0.0.1', '2026-12-11 14:22:25', '2026-12-04 14:23:01', '2026-12-04 14:22:25'),
(15, 1, '72e37918d4b0fe0865db0c8db16ffb3504aaacc51e4b3015fbfd886f84f95f42', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36', '127.0.0.1', '2026-12-11 14:23:26', '2026-12-04 14:23:33', '2026-12-04 14:23:26'),
(16, 2, '6771c054825ba71f94b1978ae6789b4fe2883dab381d8cf1b281b53836032d9b', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36', '127.0.0.1', '2026-12-11 14:35:14', '2026-12-04 14:35:37', '2026-12-04 14:35:14'),
(17, 3, '457a1f702ba2e6a8f83629cbc287da5374ec4a9037287fa2ac40432fd4475b29', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36', '127.0.0.1', '2026-12-11 14:35:40', '2026-12-04 14:36:46', '2026-12-04 14:35:40'),
(18, 2, '8a13d03c984d0f47610942219f70aabb520ae76d073c8686101546d9259bc3bc', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36', '127.0.0.1', '2026-12-11 14:37:20', '2026-12-04 14:37:35', '2026-12-04 14:37:20'),
(19, 2, '297de83f37feaf5e4264ea6e19c7f23e98438c5fc2b927f8849e6f7e946fccbc', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36', '127.0.0.1', '2026-12-11 14:37:37', '2026-12-04 14:37:47', '2026-12-04 14:37:37'),
(20, 2, '258b0d8f3b203c59a3c023fbbb6248c812d2974b4f33c7838239063524ac0b20', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36', '127.0.0.1', '2026-12-11 14:37:49', '2026-12-04 14:37:56', '2026-12-04 14:37:49'),
(21, 1, 'e5508512f623840feb859f39e32a93d28c3bd207c60f6ef5fa795eb6e7c1c572', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36', '127.0.0.1', '2026-12-11 14:39:17', '2026-12-04 14:44:18', '2026-12-04 14:39:17'),
(22, 3, '8ba58e72c94a53f988bf7ec0d2e18ff89b699b6cc89a32dac78ca9c669f9c99a', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36', '127.0.0.1', '2026-12-11 14:44:21', '2026-12-04 14:47:26', '2026-12-04 14:44:21'),
(23, 1, '73567ef959fceb3ee35cb362bd71ef50fb54495c7cd6565d5479bcaae64d4973', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36', '127.0.0.1', '2026-12-11 14:47:29', '2026-12-04 14:47:44', '2026-12-04 14:47:29'),
(24, 3, '349092ec0ad264eb02029a4521fe675d151d93bcb8b56ed42df970489c3207a7', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36', '127.0.0.1', '2026-12-11 14:47:46', '2026-12-04 14:51:57', '2026-12-04 14:47:46'),
(25, 1, 'b926cd22c7bd13baf71b56cddd26c8441bdb2273a1951518ea07c671b7a65e71', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36', '127.0.0.1', '2026-12-11 14:52:00', '2026-12-04 14:52:12', '2026-12-04 14:52:00'),
(26, 3, '7d95e7364d0f4067071380937569645f5eef21e801c95dbc9432679aa1edc1ce', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36', '127.0.0.1', '2026-12-11 14:52:15', '2026-12-04 14:52:55', '2026-12-04 14:52:15'),
(27, 1, '7cdc335ee5f24ba0a63c873d5f07ab2eb43ab2a2024de8527351269a7f7cc851', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36', '127.0.0.1', '2026-12-11 14:52:58', '2026-12-04 14:59:12', '2026-12-04 14:52:58'),
(28, 1, 'de021420080d058cbb44534b2594b1359cbacf1f4d579bff87d0f16f7a8a421f', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36', '127.0.0.1', '2026-12-11 14:59:38', '2026-12-04 14:59:59', '2026-12-04 14:59:38'),
(29, 3, 'ad520dd09ed772b0319bc834b2986f836d54084c29d0328b2549e4a35de58b1f', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36', '127.0.0.1', '2026-12-11 15:00:02', '2026-12-04 15:00:20', '2026-12-04 15:00:02'),
(30, 2, '9135c64e9e0a7489a07684c73c6cf2c960338bf56b6b9f3c280e89f4c3bd852a', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36', '127.0.0.1', '2026-12-11 15:00:23', '2026-12-04 15:31:06', '2026-12-04 15:00:23'),
(31, 2, '1fcddb4af5a93312b0317f8ef22dd05bc8769da5c4240edf7e33184cc22ccb74', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36', '127.0.0.1', '2026-12-11 15:34:01', '2026-12-04 15:44:31', '2026-12-04 15:34:01'),
(32, 3, 'db7cd7e0f1b16d384c2abf791661f2bc286fdb638dfb818fee9cb5c6ada66d98', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36', '127.0.0.1', '2026-12-11 15:44:33', '2026-12-04 15:44:42', '2026-12-04 15:44:33'),
(33, 1, '7ff9d32c513f61fb42021f5b15efa0b2acb74389c239a43522d5a7fbfdc2dba5', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36', '127.0.0.1', '2026-12-11 15:44:45', '2026-12-04 15:53:12', '2026-12-04 15:44:45'),
(34, 1, 'b96dbbe90b54305ee5a01a21f69e269a38ad3a23e7c650c8033d791f61cad58b', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36', '127.0.0.1', '2026-12-11 16:18:22', '2026-12-04 16:19:51', '2026-12-04 16:18:22'),
(35, 2, '837095c58ece328dac948ea0efa5e59fa76731e3abbfdbcc16862f6484956c7a', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36', '127.0.0.1', '2026-12-11 16:19:56', '2026-12-04 16:30:02', '2026-12-04 16:19:56'),
(36, 3, '17bca51ed9a9ef889e072c8bc0f0f08ed3c738b6ceb89767c004fc8134df920c', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36', '127.0.0.1', '2026-12-11 16:30:05', '2026-12-04 16:30:27', '2026-12-04 16:30:05'),
(37, 1, 'c7e1f3e50720984d0378c1bfc89710cd749a8fe9a52c2b1ee05fe9355a63de79', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36', '127.0.0.1', '2026-12-11 16:30:29', '2026-12-04 16:30:42', '2026-12-04 16:30:29'),
(38, 2, 'db93c77ae4e58009a1cc5d69f1499adbdc3891473a46f7ef7af4ac35147190d8', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36', '127.0.0.1', '2026-12-11 16:30:45', '2026-12-04 16:31:37', '2026-12-04 16:30:45'),
(39, 2, 'b7407f04187be9c7371603ff143883b29438847f938c0f708c810e3910c5f836', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36', '127.0.0.1', '2026-12-11 16:47:50', '2026-12-04 16:47:55', '2026-12-04 16:47:50'),
(40, 2, '1e8a6c8e7d5050dee331bf8667a48011c0a33dc0522dba2869f22127379231bb', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36', '127.0.0.1', '2026-12-11 16:48:22', NULL, '2026-12-04 16:48:22'),
(41, 2, '37397fe1a5a32360bcd5ff845ffa0f68860b827843c4415a064930d9e7db4023', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36', '127.0.0.1', '2026-12-11 16:48:31', '2026-12-04 16:48:36', '2026-12-04 16:48:31'),
(42, 1, '5e11c8b4170e6a67a1968a50452f7cc16ce1a5421c9098dcf73ed242fff42daa', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36', '127.0.0.1', '2026-12-11 16:48:38', '2026-12-04 16:49:32', '2026-12-04 16:48:38'),
(43, 3, 'af2f2ae9a8c095a27b6fb4619c1327e0391b0b7c49845d09329fd113c41eed83', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36', '127.0.0.1', '2026-12-11 16:49:34', '2026-12-04 16:50:17', '2026-12-04 16:49:34'),
(44, 2, '001e0631fb71d9f6fd48bc764241aae22017ae3c4438b40d4d044fea5fe22d06', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36', '127.0.0.1', '2026-12-11 16:50:19', '2026-12-04 16:53:30', '2026-12-04 16:50:19'),
(45, 3, '80a8b21b4ca29f3f5251666723e872f6e0e0af93cf46ecc78e8e26490bac6be0', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36', '127.0.0.1', '2026-12-11 16:53:35', '2026-12-04 16:55:28', '2026-12-04 16:53:35'),
(46, 1, '05ec41c1138f86775db5c3bd71283ce3d6e93149b08d84ae638e558ef0e7b19c', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36', '127.0.0.1', '2026-12-11 16:55:31', '2026-12-04 16:55:37', '2026-12-04 16:55:31'),
(47, 2, 'c28af26826c5c0bc0b776e062440eb057e40805dfb86c66b56f04c8756231ce4', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36', '127.0.0.1', '2026-12-11 16:55:41', '2026-12-04 18:31:48', '2026-12-04 16:55:41'),
(48, 1, '873e53e55ca823be59e705702ace973b896759a8bfb55eb49b0529806d6c46a5', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36', '127.0.0.1', '2026-12-11 18:31:50', '2026-12-04 18:33:01', '2026-12-04 18:31:50'),
(49, 3, '6e2712c44c0eb847d589cef70179b8383595783bf3160d7dbf7536492d572edd', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36', '127.0.0.1', '2026-12-11 18:33:03', '2026-12-04 19:01:58', '2026-12-04 18:33:03'),
(50, 3, '7ace621a92e5fa0f70675046f4db5749e27326f082ebedaf6ad5a4b5b4e14db0', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36', '127.0.0.1', '2026-12-11 19:02:30', '2026-12-04 19:04:03', '2026-12-04 19:02:30'),
(51, 1, '514fe240031ff891576bc177836207db1e8e6846abb7c38d84cb8bcd9b7b9f9f', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36', '127.0.0.1', '2026-12-11 19:04:05', '2026-12-04 19:11:09', '2026-12-04 19:04:05'),
(52, 2, '48f5479ed19bf7424423bc2e42d0473223b77a685d6df2c6d3954a5edd41979b', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36', '127.0.0.1', '2026-12-11 19:11:15', '2026-12-04 19:12:03', '2026-12-04 19:11:15'),
(53, 3, '83a48b1aeb3a2a58d10b0c097274ec085207643b55857a01215b52203b968333', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36', '127.0.0.1', '2026-12-11 19:12:06', '2026-12-04 19:12:53', '2026-12-04 19:12:06'),
(54, 2, '1feb8f9fcb50f6ad8b36c8808e0182e53b0ad3fed2617eef17185cb34aa69ce0', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36', '127.0.0.1', '2026-12-11 19:12:56', '2026-12-04 19:28:10', '2026-12-04 19:12:56'),
(55, 1, '330539cf777082943a12dc05099df80ed06c3dbf150c2e631fff12e97f34edb2', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36', '127.0.0.1', '2026-12-11 19:28:12', '2026-12-04 19:28:37', '2026-12-04 19:28:12'),
(56, 3, 'e6819e71fa9d2ff9a58c8e730e723eec4bae99a440956f841feb2f8a7f192e13', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36', '127.0.0.1', '2026-12-11 19:28:40', '2026-12-04 19:28:47', '2026-12-04 19:28:40'),
(57, 2, '4c8cb24d8fde65c00feeec8092f0b082b2e4690a55c8017d44bea41abf697a6a', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36', '127.0.0.1', '2026-12-11 19:28:51', NULL, '2026-12-04 19:28:51');

-- --------------------------------------------------------

--
-- Cấu trúc bảng cho bảng `roles`
--

CREATE TABLE `roles` (
  `id` tinyint(3) UNSIGNED NOT NULL,
  `code` varchar(20) NOT NULL,
  `name` varchar(50) NOT NULL,
  `description` varchar(255) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Đang đổ dữ liệu cho bảng `roles`
--

INSERT INTO `roles` (`id`, `code`, `name`, `description`) VALUES
(1, 'CANDIDATE', 'Ứng viên', 'Tìm việc, nộp hồ sơ, theo dõi trạng thái'),
(2, 'RECRUITER', 'Nhà tuyển dụng', 'Đăng tin, xử lý hồ sơ ứng tuyển'),
(3, 'ADMIN', 'Quản trị viên', 'Quản lý người dùng, duyệt tin, danh mục, thống kê');

-- --------------------------------------------------------

--
-- Cấu trúc bảng cho bảng `saved_jobs`
--

CREATE TABLE `saved_jobs` (
  `id` bigint(20) UNSIGNED NOT NULL,
  `candidate_id` bigint(20) UNSIGNED NOT NULL,
  `job_id` bigint(20) UNSIGNED NOT NULL,
  `created_at` datetime NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Đang đổ dữ liệu cho bảng `saved_jobs`
--

INSERT INTO `saved_jobs` (`id`, `candidate_id`, `job_id`, `created_at`) VALUES
(1, 2, 3, '2026-12-04 19:18:10'),
(2, 2, 1, '2026-12-04 19:27:18'),
(3, 2, 4, '2026-12-04 19:27:29');

-- --------------------------------------------------------

--
-- Cấu trúc bảng cho bảng `skills`
--

CREATE TABLE `skills` (
  `id` bigint(20) UNSIGNED NOT NULL,
  `profile_id` bigint(20) UNSIGNED NOT NULL,
  `name` varchar(100) NOT NULL,
  `level` enum('BEGINNER','INTERMEDIATE','ADVANCED','EXPERT') NOT NULL DEFAULT 'INTERMEDIATE'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- --------------------------------------------------------

--
-- Cấu trúc bảng cho bảng `users`
--

CREATE TABLE `users` (
  `id` bigint(20) UNSIGNED NOT NULL,
  `role_id` tinyint(3) UNSIGNED NOT NULL,
  `email` varchar(255) NOT NULL,
  `password_hash` varchar(255) NOT NULL,
  `full_name` varchar(150) NOT NULL,
  `is_active` tinyint(1) NOT NULL DEFAULT 1,
  `email_verified_at` datetime DEFAULT NULL,
  `last_login_at` datetime DEFAULT NULL,
  `created_at` datetime NOT NULL DEFAULT current_timestamp(),
  `updated_at` datetime NOT NULL DEFAULT current_timestamp() ON UPDATE current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Đang đổ dữ liệu cho bảng `users`
--

INSERT INTO `users` (`id`, `role_id`, `email`, `password_hash`, `full_name`, `is_active`, `email_verified_at`, `last_login_at`, `created_at`, `updated_at`) VALUES
(1, 3, 'admin@example.com', '$2b$12$.aMiSJrt08wPahHK/hOGvetXOQVHV.l9mA9gEKYpdneJYFjMynGOS', 'System Admin', 1, '2026-12-04 13:41:36', '2026-12-04 19:28:12', '2026-12-04 13:41:36', '2026-12-04 19:28:12'),
(2, 1, 'toanho2010@gmail.com', '$2b$12$v77T7ugihRRXRq2kHzFKde5NA3CWB4/Dn5E.I822Pe8nkv4QjjZv.', 'Hồ Anh Toàn', 1, NULL, '2026-12-04 19:28:51', '2026-12-04 13:45:22', '2026-12-04 19:28:51'),
(3, 2, 'ht6744937@gmail.com', '$2b$12$z8AeB4di4YYRABJdVVjeEuSByMaTx4xW/FVioqRwTVSNWwNdpfI5q', 'Trần Minh Trí', 1, NULL, '2026-12-04 19:28:40', '2026-12-04 13:51:23', '2026-12-04 19:28:40'),
(4, 2, 'hr@novatech.vn', '$2b$12$Fk061ufJGoup8P/g2Q.51.zB37EJvtryWTyMHfAYYLVYcXuA8UbLq', 'Nguyễn Hoàng Nam', 1, '2026-12-04 15:43:22', NULL, '2026-12-04 15:43:23', '2026-12-04 15:43:23'),
(5, 2, 'hr@minhphat.vn', '$2b$12$Fk061ufJGoup8P/g2Q.51.zB37EJvtryWTyMHfAYYLVYcXuA8UbLq', 'Lê Thị Thu Hà', 1, '2026-12-04 15:43:22', NULL, '2026-12-04 15:43:23', '2026-12-04 15:43:23'),
(6, 2, 'hr@pixelmedia.vn', '$2b$12$Fk061ufJGoup8P/g2Q.51.zB37EJvtryWTyMHfAYYLVYcXuA8UbLq', 'Phạm Quang Huy', 1, '2026-12-04 15:43:22', NULL, '2026-12-04 15:43:23', '2026-12-04 15:43:23'),
(7, 2, 'hr@vietan-audit.vn', '$2b$12$Fk061ufJGoup8P/g2Q.51.zB37EJvtryWTyMHfAYYLVYcXuA8UbLq', 'Trần Ngọc Lan', 1, '2026-12-04 15:43:22', NULL, '2026-12-04 15:43:23', '2026-12-04 15:43:23'),
(8, 2, 'hr@edubright.vn', '$2b$12$Fk061ufJGoup8P/g2Q.51.zB37EJvtryWTyMHfAYYLVYcXuA8UbLq', 'Vũ Minh Đức', 1, '2026-12-04 15:43:22', NULL, '2026-12-04 15:43:23', '2026-12-04 15:43:23'),
(9, 2, 'hr@daiviet-tech.vn', '$2b$12$Fk061ufJGoup8P/g2Q.51.zB37EJvtryWTyMHfAYYLVYcXuA8UbLq', 'Đỗ Văn Hùng', 1, '2026-12-04 15:43:22', NULL, '2026-12-04 15:43:23', '2026-12-04 15:43:23'),
(10, 2, 'hr@tamanpharma.vn', '$2b$12$Fk061ufJGoup8P/g2Q.51.zB37EJvtryWTyMHfAYYLVYcXuA8UbLq', 'Nguyễn Thị Mai Anh', 1, '2026-12-04 15:43:22', NULL, '2026-12-04 15:43:23', '2026-12-04 15:43:23'),
(11, 2, 'hr@namphuong-logistics.vn', '$2b$12$Fk061ufJGoup8P/g2Q.51.zB37EJvtryWTyMHfAYYLVYcXuA8UbLq', 'Bùi Quốc Khánh', 1, '2026-12-04 15:43:22', NULL, '2026-12-04 15:43:23', '2026-12-04 15:43:23');

-- --------------------------------------------------------

--
-- Cấu trúc đóng vai cho view `v_admin_overview`
-- (See below for the actual view)
--
CREATE TABLE `v_admin_overview` (
`total_candidates` bigint(21)
,`total_recruiters` bigint(21)
,`total_jobs` bigint(21)
,`jobs_pending_review` bigint(21)
,`jobs_active` bigint(21)
,`total_applications` bigint(21)
,`total_hired` bigint(21)
,`open_reports` bigint(21)
);

-- --------------------------------------------------------

--
-- Cấu trúc đóng vai cho view `v_applications_pending`
-- (See below for the actual view)
--
CREATE TABLE `v_applications_pending` (
`application_id` bigint(20) unsigned
,`job_id` bigint(20) unsigned
,`job_title` varchar(200)
,`recruiter_id` bigint(20) unsigned
,`applied_at` datetime
,`days_waiting` int(8)
);

-- --------------------------------------------------------

--
-- Cấu trúc đóng vai cho view `v_category_stats`
-- (See below for the actual view)
--
CREATE TABLE `v_category_stats` (
`category_id` int(10) unsigned
,`category_name` varchar(120)
,`total_jobs` bigint(21)
,`total_applications` bigint(21)
,`total_hired` decimal(23,0)
);

-- --------------------------------------------------------

--
-- Cấu trúc đóng vai cho view `v_jobs_expiring_soon`
-- (See below for the actual view)
--
CREATE TABLE `v_jobs_expiring_soon` (
`job_id` bigint(20) unsigned
,`title` varchar(200)
,`company_id` bigint(20) unsigned
,`recruiter_id` bigint(20) unsigned
,`deadline` date
,`days_left` int(8)
);

-- --------------------------------------------------------

--
-- Cấu trúc đóng vai cho view `v_recruiter_stats`
-- (See below for the actual view)
--
CREATE TABLE `v_recruiter_stats` (
`recruiter_id` bigint(20) unsigned
,`total_jobs` bigint(21)
,`active_jobs` bigint(21)
,`total_applications` bigint(21)
,`cnt_submitted` decimal(23,0)
,`cnt_viewed` decimal(23,0)
,`cnt_interview` decimal(23,0)
,`cnt_hired` decimal(23,0)
,`cnt_rejected` decimal(23,0)
,`hired_rate_pct` decimal(29,2)
);

--
-- Chỉ mục cho các bảng đã đổ
--

--
-- Chỉ mục cho bảng `applications`
--
ALTER TABLE `applications`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `uq_app_job_candidate` (`job_id`,`candidate_id`),
  ADD KEY `idx_app_job_status` (`job_id`,`status`,`applied_at`),
  ADD KEY `idx_app_candidate` (`candidate_id`,`applied_at`),
  ADD KEY `idx_app_status_time` (`status`,`applied_at`),
  ADD KEY `fk_app_cv` (`cv_id`);

--
-- Chỉ mục cho bảng `application_status_history`
--
ALTER TABLE `application_status_history`
  ADD PRIMARY KEY (`id`),
  ADD KEY `idx_ash_app` (`application_id`,`changed_at`),
  ADD KEY `fk_ash_by` (`changed_by`);

--
-- Chỉ mục cho bảng `candidate_cvs`
--
ALTER TABLE `candidate_cvs`
  ADD PRIMARY KEY (`id`),
  ADD KEY `idx_cv_candidate` (`candidate_id`,`is_default`);

--
-- Chỉ mục cho bảng `candidate_profiles`
--
ALTER TABLE `candidate_profiles`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `uq_cp_user` (`user_id`);

--
-- Chỉ mục cho bảng `categories`
--
ALTER TABLE `categories`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `uq_cat_name` (`name`),
  ADD UNIQUE KEY `uq_cat_slug` (`slug`);

--
-- Chỉ mục cho bảng `companies`
--
ALTER TABLE `companies`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `uq_company_owner` (`owner_id`),
  ADD KEY `idx_company_name` (`name`);

--
-- Chỉ mục cho bảng `educations`
--
ALTER TABLE `educations`
  ADD PRIMARY KEY (`id`),
  ADD KEY `idx_edu_profile` (`profile_id`);

--
-- Chỉ mục cho bảng `email_verification_tokens`
--
ALTER TABLE `email_verification_tokens`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `uq_evt_token` (`token_hash`),
  ADD KEY `idx_evt_user` (`user_id`);

--
-- Chỉ mục cho bảng `experiences`
--
ALTER TABLE `experiences`
  ADD PRIMARY KEY (`id`),
  ADD KEY `idx_exp_profile` (`profile_id`);

--
-- Chỉ mục cho bảng `jobs`
--
ALTER TABLE `jobs`
  ADD PRIMARY KEY (`id`),
  ADD KEY `idx_jobs_company_status` (`company_id`,`status`),
  ADD KEY `idx_jobs_list` (`status`,`created_at`),
  ADD KEY `idx_jobs_filter` (`category_id`,`location_id`,`status`),
  ADD KEY `idx_jobs_salary` (`salary_min`,`salary_max`),
  ADD KEY `idx_jobs_deadline` (`status`,`deadline`),
  ADD KEY `fk_jobs_location` (`location_id`);
ALTER TABLE `jobs` ADD FULLTEXT KEY `ft_jobs_search` (`title`,`description`);

--
-- Chỉ mục cho bảng `job_moderation`
--
ALTER TABLE `job_moderation`
  ADD PRIMARY KEY (`id`),
  ADD KEY `idx_jm_job` (`job_id`,`created_at`),
  ADD KEY `idx_jm_status` (`status`,`created_at`),
  ADD KEY `fk_jm_reviewer` (`reviewer_id`);

--
-- Chỉ mục cho bảng `job_positions`
--
ALTER TABLE `job_positions`
  ADD PRIMARY KEY (`id`),
  ADD KEY `idx_jp_job` (`job_id`,`sort_order`);

--
-- Chỉ mục cho bảng `job_reports`
--
ALTER TABLE `job_reports`
  ADD PRIMARY KEY (`id`),
  ADD KEY `idx_jrep_job` (`job_id`),
  ADD KEY `idx_jrep_status` (`status`,`created_at`),
  ADD KEY `fk_jrep_reporter` (`reporter_id`),
  ADD KEY `fk_jrep_handler` (`handled_by`);

--
-- Chỉ mục cho bảng `job_requirements`
--
ALTER TABLE `job_requirements`
  ADD PRIMARY KEY (`id`),
  ADD KEY `idx_jr_job` (`job_id`,`sort_order`),
  ADD KEY `idx_jr_position` (`position_id`);

--
-- Chỉ mục cho bảng `locations`
--
ALTER TABLE `locations`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `uq_loc_name` (`name`),
  ADD UNIQUE KEY `uq_loc_slug` (`slug`);

--
-- Chỉ mục cho bảng `login_attempts`
--
ALTER TABLE `login_attempts`
  ADD PRIMARY KEY (`id`),
  ADD KEY `idx_la_email_time` (`email`,`created_at`),
  ADD KEY `idx_la_ip_time` (`ip_address`,`created_at`),
  ADD KEY `fk_la_user` (`user_id`);

--
-- Chỉ mục cho bảng `notifications`
--
ALTER TABLE `notifications`
  ADD PRIMARY KEY (`id`),
  ADD KEY `idx_noti_user` (`user_id`,`is_read`,`created_at`),
  ADD KEY `idx_noti_ref` (`type`,`ref_type`,`ref_id`,`created_at`);

--
-- Chỉ mục cho bảng `password_reset_tokens`
--
ALTER TABLE `password_reset_tokens`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `uq_prt_token` (`token_hash`),
  ADD KEY `idx_prt_user` (`user_id`);

--
-- Chỉ mục cho bảng `refresh_tokens`
--
ALTER TABLE `refresh_tokens`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `uq_rt_token` (`token_hash`),
  ADD KEY `idx_rt_user` (`user_id`,`revoked_at`);

--
-- Chỉ mục cho bảng `roles`
--
ALTER TABLE `roles`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `uq_roles_code` (`code`);

--
-- Chỉ mục cho bảng `saved_jobs`
--
ALTER TABLE `saved_jobs`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `uq_saved_job_candidate` (`candidate_id`,`job_id`),
  ADD KEY `idx_saved_candidate_time` (`candidate_id`,`created_at`),
  ADD KEY `fk_saved_job` (`job_id`);

--
-- Chỉ mục cho bảng `skills`
--
ALTER TABLE `skills`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `uq_skill_profile_name` (`profile_id`,`name`);

--
-- Chỉ mục cho bảng `users`
--
ALTER TABLE `users`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `uq_users_email` (`email`),
  ADD KEY `idx_users_role_active` (`role_id`,`is_active`),
  ADD KEY `idx_users_name` (`full_name`);

--
-- AUTO_INCREMENT cho các bảng đã đổ
--

--
-- AUTO_INCREMENT cho bảng `applications`
--
ALTER TABLE `applications`
  MODIFY `id` bigint(20) UNSIGNED NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=2;

--
-- AUTO_INCREMENT cho bảng `application_status_history`
--
ALTER TABLE `application_status_history`
  MODIFY `id` bigint(20) UNSIGNED NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=5;

--
-- AUTO_INCREMENT cho bảng `candidate_cvs`
--
ALTER TABLE `candidate_cvs`
  MODIFY `id` bigint(20) UNSIGNED NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=2;

--
-- AUTO_INCREMENT cho bảng `candidate_profiles`
--
ALTER TABLE `candidate_profiles`
  MODIFY `id` bigint(20) UNSIGNED NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=2;

--
-- AUTO_INCREMENT cho bảng `categories`
--
ALTER TABLE `categories`
  MODIFY `id` int(10) UNSIGNED NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=11;

--
-- AUTO_INCREMENT cho bảng `companies`
--
ALTER TABLE `companies`
  MODIFY `id` bigint(20) UNSIGNED NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=10;

--
-- AUTO_INCREMENT cho bảng `educations`
--
ALTER TABLE `educations`
  MODIFY `id` bigint(20) UNSIGNED NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT cho bảng `email_verification_tokens`
--
ALTER TABLE `email_verification_tokens`
  MODIFY `id` bigint(20) UNSIGNED NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=3;

--
-- AUTO_INCREMENT cho bảng `experiences`
--
ALTER TABLE `experiences`
  MODIFY `id` bigint(20) UNSIGNED NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT cho bảng `jobs`
--
ALTER TABLE `jobs`
  MODIFY `id` bigint(20) UNSIGNED NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT cho bảng `job_moderation`
--
ALTER TABLE `job_moderation`
  MODIFY `id` bigint(20) UNSIGNED NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=34;

--
-- AUTO_INCREMENT cho bảng `job_positions`
--
ALTER TABLE `job_positions`
  MODIFY `id` bigint(20) UNSIGNED NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=31;

--
-- AUTO_INCREMENT cho bảng `job_reports`
--
ALTER TABLE `job_reports`
  MODIFY `id` bigint(20) UNSIGNED NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=2;

--
-- AUTO_INCREMENT cho bảng `job_requirements`
--
ALTER TABLE `job_requirements`
  MODIFY `id` bigint(20) UNSIGNED NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=80;

--
-- AUTO_INCREMENT cho bảng `locations`
--
ALTER TABLE `locations`
  MODIFY `id` int(10) UNSIGNED NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=11;

--
-- AUTO_INCREMENT cho bảng `login_attempts`
--
ALTER TABLE `login_attempts`
  MODIFY `id` bigint(20) UNSIGNED NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=60;

--
-- AUTO_INCREMENT cho bảng `notifications`
--
ALTER TABLE `notifications`
  MODIFY `id` bigint(20) UNSIGNED NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=17;

--
-- AUTO_INCREMENT cho bảng `password_reset_tokens`
--
ALTER TABLE `password_reset_tokens`
  MODIFY `id` bigint(20) UNSIGNED NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=3;

--
-- AUTO_INCREMENT cho bảng `refresh_tokens`
--
ALTER TABLE `refresh_tokens`
  MODIFY `id` bigint(20) UNSIGNED NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=58;

--
-- AUTO_INCREMENT cho bảng `roles`
--
ALTER TABLE `roles`
  MODIFY `id` tinyint(3) UNSIGNED NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=4;

--
-- AUTO_INCREMENT cho bảng `saved_jobs`
--
ALTER TABLE `saved_jobs`
  MODIFY `id` bigint(20) UNSIGNED NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=4;

--
-- AUTO_INCREMENT cho bảng `skills`
--
ALTER TABLE `skills`
  MODIFY `id` bigint(20) UNSIGNED NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT cho bảng `users`
--
ALTER TABLE `users`
  MODIFY `id` bigint(20) UNSIGNED NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=12;

-- --------------------------------------------------------

--
-- Cấu trúc cho view `v_admin_overview`
--
DROP TABLE IF EXISTS `v_admin_overview`;

CREATE ALGORITHM=UNDEFINED DEFINER=`root`@`localhost` SQL SECURITY DEFINER VIEW `v_admin_overview`  AS SELECT (select count(0) from (`users` `u` join `roles` `r` on(`r`.`id` = `u`.`role_id`)) where `r`.`code` = 'CANDIDATE') AS `total_candidates`, (select count(0) from (`users` `u` join `roles` `r` on(`r`.`id` = `u`.`role_id`)) where `r`.`code` = 'RECRUITER') AS `total_recruiters`, (select count(0) from `jobs`) AS `total_jobs`, (select count(0) from `jobs` where `jobs`.`status` = 'PENDING') AS `jobs_pending_review`, (select count(0) from `jobs` where `jobs`.`status` = 'APPROVED') AS `jobs_active`, (select count(0) from `applications`) AS `total_applications`, (select count(0) from `applications` where `applications`.`status` = 'HIRED') AS `total_hired`, (select count(0) from `job_reports` where `job_reports`.`status` = 'OPEN') AS `open_reports` ;

-- --------------------------------------------------------

--
-- Cấu trúc cho view `v_applications_pending`
--
DROP TABLE IF EXISTS `v_applications_pending`;

CREATE ALGORITHM=UNDEFINED DEFINER=`root`@`localhost` SQL SECURITY DEFINER VIEW `v_applications_pending`  AS SELECT `a`.`id` AS `application_id`, `a`.`job_id` AS `job_id`, `j`.`title` AS `job_title`, `c`.`owner_id` AS `recruiter_id`, `a`.`applied_at` AS `applied_at`, to_days(current_timestamp()) - to_days(`a`.`applied_at`) AS `days_waiting` FROM ((`applications` `a` join `jobs` `j` on(`j`.`id` = `a`.`job_id`)) join `companies` `c` on(`c`.`id` = `j`.`company_id`)) WHERE `a`.`status` in ('SUBMITTED','VIEWED') AND `a`.`applied_at` < current_timestamp() - interval 3 day ;

-- --------------------------------------------------------

--
-- Cấu trúc cho view `v_category_stats`
--
DROP TABLE IF EXISTS `v_category_stats`;

CREATE ALGORITHM=UNDEFINED DEFINER=`root`@`localhost` SQL SECURITY DEFINER VIEW `v_category_stats`  AS SELECT `cat`.`id` AS `category_id`, `cat`.`name` AS `category_name`, count(distinct `j`.`id`) AS `total_jobs`, count(`a`.`id`) AS `total_applications`, sum(`a`.`status` = 'HIRED') AS `total_hired` FROM ((`categories` `cat` left join `jobs` `j` on(`j`.`category_id` = `cat`.`id`)) left join `applications` `a` on(`a`.`job_id` = `j`.`id`)) GROUP BY `cat`.`id`, `cat`.`name` ;

-- --------------------------------------------------------

--
-- Cấu trúc cho view `v_jobs_expiring_soon`
--
DROP TABLE IF EXISTS `v_jobs_expiring_soon`;

CREATE ALGORITHM=UNDEFINED DEFINER=`root`@`localhost` SQL SECURITY DEFINER VIEW `v_jobs_expiring_soon`  AS SELECT `j`.`id` AS `job_id`, `j`.`title` AS `title`, `j`.`company_id` AS `company_id`, `c`.`owner_id` AS `recruiter_id`, `j`.`deadline` AS `deadline`, to_days(`j`.`deadline`) - to_days(curdate()) AS `days_left` FROM (`jobs` `j` join `companies` `c` on(`c`.`id` = `j`.`company_id`)) WHERE `j`.`status` = 'APPROVED' AND `j`.`deadline` between curdate() and curdate() + interval 7 day ;

-- --------------------------------------------------------

--
-- Cấu trúc cho view `v_recruiter_stats`
--
DROP TABLE IF EXISTS `v_recruiter_stats`;

CREATE ALGORITHM=UNDEFINED DEFINER=`root`@`localhost` SQL SECURITY DEFINER VIEW `v_recruiter_stats`  AS SELECT `c`.`owner_id` AS `recruiter_id`, count(distinct `j`.`id`) AS `total_jobs`, count(distinct case when `j`.`status` = 'APPROVED' then `j`.`id` end) AS `active_jobs`, count(`a`.`id`) AS `total_applications`, sum(`a`.`status` = 'SUBMITTED') AS `cnt_submitted`, sum(`a`.`status` = 'VIEWED') AS `cnt_viewed`, sum(`a`.`status` = 'INTERVIEW') AS `cnt_interview`, sum(`a`.`status` = 'HIRED') AS `cnt_hired`, sum(`a`.`status` = 'REJECTED') AS `cnt_rejected`, round(100 * sum(`a`.`status` = 'HIRED') / nullif(count(`a`.`id`),0),2) AS `hired_rate_pct` FROM ((`companies` `c` left join `jobs` `j` on(`j`.`company_id` = `c`.`id`)) left join `applications` `a` on(`a`.`job_id` = `j`.`id`)) GROUP BY `c`.`owner_id` ;

--
-- Ràng buộc đối với các bảng kết xuất
--

--
-- Ràng buộc cho bảng `applications`
--
ALTER TABLE `applications`
  ADD CONSTRAINT `fk_app_candidate` FOREIGN KEY (`candidate_id`) REFERENCES `users` (`id`) ON DELETE CASCADE,
  ADD CONSTRAINT `fk_app_cv` FOREIGN KEY (`cv_id`) REFERENCES `candidate_cvs` (`id`) ON DELETE SET NULL,
  ADD CONSTRAINT `fk_app_job` FOREIGN KEY (`job_id`) REFERENCES `jobs` (`id`) ON DELETE CASCADE;

--
-- Ràng buộc cho bảng `application_status_history`
--
ALTER TABLE `application_status_history`
  ADD CONSTRAINT `fk_ash_app` FOREIGN KEY (`application_id`) REFERENCES `applications` (`id`) ON DELETE CASCADE,
  ADD CONSTRAINT `fk_ash_by` FOREIGN KEY (`changed_by`) REFERENCES `users` (`id`) ON DELETE SET NULL;

--
-- Ràng buộc cho bảng `candidate_cvs`
--
ALTER TABLE `candidate_cvs`
  ADD CONSTRAINT `fk_cv_candidate` FOREIGN KEY (`candidate_id`) REFERENCES `users` (`id`) ON DELETE CASCADE;

--
-- Ràng buộc cho bảng `candidate_profiles`
--
ALTER TABLE `candidate_profiles`
  ADD CONSTRAINT `fk_cp_user` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE;

--
-- Ràng buộc cho bảng `companies`
--
ALTER TABLE `companies`
  ADD CONSTRAINT `fk_company_owner` FOREIGN KEY (`owner_id`) REFERENCES `users` (`id`) ON DELETE CASCADE;

--
-- Ràng buộc cho bảng `educations`
--
ALTER TABLE `educations`
  ADD CONSTRAINT `fk_edu_profile` FOREIGN KEY (`profile_id`) REFERENCES `candidate_profiles` (`id`) ON DELETE CASCADE;

--
-- Ràng buộc cho bảng `email_verification_tokens`
--
ALTER TABLE `email_verification_tokens`
  ADD CONSTRAINT `fk_evt_user` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE;

--
-- Ràng buộc cho bảng `experiences`
--
ALTER TABLE `experiences`
  ADD CONSTRAINT `fk_exp_profile` FOREIGN KEY (`profile_id`) REFERENCES `candidate_profiles` (`id`) ON DELETE CASCADE;

--
-- Ràng buộc cho bảng `jobs`
--
ALTER TABLE `jobs`
  ADD CONSTRAINT `fk_jobs_category` FOREIGN KEY (`category_id`) REFERENCES `categories` (`id`),
  ADD CONSTRAINT `fk_jobs_company` FOREIGN KEY (`company_id`) REFERENCES `companies` (`id`) ON DELETE CASCADE,
  ADD CONSTRAINT `fk_jobs_location` FOREIGN KEY (`location_id`) REFERENCES `locations` (`id`);

--
-- Ràng buộc cho bảng `job_moderation`
--
ALTER TABLE `job_moderation`
  ADD CONSTRAINT `fk_jm_job` FOREIGN KEY (`job_id`) REFERENCES `jobs` (`id`) ON DELETE CASCADE,
  ADD CONSTRAINT `fk_jm_reviewer` FOREIGN KEY (`reviewer_id`) REFERENCES `users` (`id`) ON DELETE SET NULL;

--
-- Ràng buộc cho bảng `job_positions`
--
ALTER TABLE `job_positions`
  ADD CONSTRAINT `fk_jp_job` FOREIGN KEY (`job_id`) REFERENCES `jobs` (`id`) ON DELETE CASCADE;

--
-- Ràng buộc cho bảng `job_reports`
--
ALTER TABLE `job_reports`
  ADD CONSTRAINT `fk_jrep_handler` FOREIGN KEY (`handled_by`) REFERENCES `users` (`id`) ON DELETE SET NULL,
  ADD CONSTRAINT `fk_jrep_job` FOREIGN KEY (`job_id`) REFERENCES `jobs` (`id`) ON DELETE CASCADE,
  ADD CONSTRAINT `fk_jrep_reporter` FOREIGN KEY (`reporter_id`) REFERENCES `users` (`id`) ON DELETE SET NULL;

--
-- Ràng buộc cho bảng `job_requirements`
--
ALTER TABLE `job_requirements`
  ADD CONSTRAINT `fk_jr_job` FOREIGN KEY (`job_id`) REFERENCES `jobs` (`id`) ON DELETE CASCADE,
  ADD CONSTRAINT `fk_jr_position` FOREIGN KEY (`position_id`) REFERENCES `job_positions` (`id`) ON DELETE CASCADE;

--
-- Ràng buộc cho bảng `login_attempts`
--
ALTER TABLE `login_attempts`
  ADD CONSTRAINT `fk_la_user` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE SET NULL;

--
-- Ràng buộc cho bảng `notifications`
--
ALTER TABLE `notifications`
  ADD CONSTRAINT `fk_noti_user` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE;

--
-- Ràng buộc cho bảng `password_reset_tokens`
--
ALTER TABLE `password_reset_tokens`
  ADD CONSTRAINT `fk_prt_user` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE;

--
-- Ràng buộc cho bảng `refresh_tokens`
--
ALTER TABLE `refresh_tokens`
  ADD CONSTRAINT `fk_rt_user` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE;

--
-- Ràng buộc cho bảng `saved_jobs`
--
ALTER TABLE `saved_jobs`
  ADD CONSTRAINT `fk_saved_candidate` FOREIGN KEY (`candidate_id`) REFERENCES `users` (`id`) ON DELETE CASCADE,
  ADD CONSTRAINT `fk_saved_job` FOREIGN KEY (`job_id`) REFERENCES `jobs` (`id`) ON DELETE CASCADE;

--
-- Ràng buộc cho bảng `skills`
--
ALTER TABLE `skills`
  ADD CONSTRAINT `fk_skill_profile` FOREIGN KEY (`profile_id`) REFERENCES `candidate_profiles` (`id`) ON DELETE CASCADE;

--
-- Ràng buộc cho bảng `users`
--
ALTER TABLE `users`
  ADD CONSTRAINT `fk_users_role` FOREIGN KEY (`role_id`) REFERENCES `roles` (`id`);
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;

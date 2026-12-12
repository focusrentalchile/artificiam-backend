-- Artificiam database schema (MySQL 8, InnoDB, utf8mb4)
-- Generated from the SQLAlchemy models: python -m app.cli export-schema
-- Do not edit by hand; change the models and regenerate.
-- WARNING: running this script drops and recreates every table.

CREATE DATABASE IF NOT EXISTS artificiam
  CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE artificiam;

SET FOREIGN_KEY_CHECKS = 0;
DROP TABLE IF EXISTS `posts`;
DROP TABLE IF EXISTS `contact_requests`;
DROP TABLE IF EXISTS `users`;
DROP TABLE IF EXISTS `product_features`;
DROP TABLE IF EXISTS `social_links`;
DROP TABLE IF EXISTS `roles`;
DROP TABLE IF EXISTS `products`;
DROP TABLE IF EXISTS `legal_documents`;

CREATE TABLE legal_documents (
	legal_document_id BIGINT UNSIGNED NOT NULL COMMENT 'Auto-increment primary key of the legal document' AUTO_INCREMENT, 
	code ENUM('terms','privacy') NOT NULL COMMENT 'Which document this is: terms (terms of use) or privacy (privacy policy)', 
	title VARCHAR(150) NOT NULL COMMENT 'Heading shown above the document', 
	body MEDIUMTEXT NOT NULL COMMENT 'Sanitized HTML content written in the rich text editor', 
	created_at DATETIME NOT NULL COMMENT 'Date and time when the record was created' DEFAULT CURRENT_TIMESTAMP, 
	updated_at DATETIME NOT NULL COMMENT 'Date and time when the record was last modified' DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP, 
	CONSTRAINT pk_legal_documents PRIMARY KEY (legal_document_id), 
	CONSTRAINT uq_legal_documents_code UNIQUE (code)
)ENGINE=InnoDB CHARSET=utf8mb4 COMMENT='Legal texts shown on the public website (terms, privacy)' COLLATE utf8mb4_unicode_ci;

CREATE TABLE products (
	product_id BIGINT UNSIGNED NOT NULL COMMENT 'Auto-increment primary key of the product' AUTO_INCREMENT, 
	name VARCHAR(120) NOT NULL COMMENT 'Commercial name of the product', 
	slug VARCHAR(140) NOT NULL COMMENT 'Unique URL-friendly identifier of the product', 
	tagline VARCHAR(255) NOT NULL COMMENT 'One-line value proposition shown under the product name', 
	description TEXT NOT NULL COMMENT 'Long description of what the product does', 
	website_url VARCHAR(255) COMMENT 'Optional external URL where the product can be visited', 
	is_published BOOL NOT NULL COMMENT 'Whether the product is visible on the public website (1) or hidden (0)' DEFAULT false, 
	sort_order INTEGER NOT NULL COMMENT 'Ascending display order' DEFAULT '0', 
	created_at DATETIME NOT NULL COMMENT 'Date and time when the record was created' DEFAULT CURRENT_TIMESTAMP, 
	updated_at DATETIME NOT NULL COMMENT 'Date and time when the record was last modified' DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP, 
	CONSTRAINT pk_products PRIMARY KEY (product_id), 
	CONSTRAINT uq_products_slug UNIQUE (slug)
)ENGINE=InnoDB CHARSET=utf8mb4 COMMENT='Software products offered by Artificiam (e.g. TuComité)' COLLATE utf8mb4_unicode_ci;

CREATE TABLE roles (
	role_id BIGINT UNSIGNED NOT NULL COMMENT 'Auto-increment primary key of the role' AUTO_INCREMENT, 
	code VARCHAR(50) NOT NULL COMMENT 'Unique machine-readable role code (admin, editor)', 
	name VARCHAR(100) NOT NULL COMMENT 'Human-readable role name displayed in the admin panel', 
	description VARCHAR(255) COMMENT 'Optional explanation of the permissions granted by the role', 
	created_at DATETIME NOT NULL COMMENT 'Date and time when the record was created' DEFAULT CURRENT_TIMESTAMP, 
	updated_at DATETIME NOT NULL COMMENT 'Date and time when the record was last modified' DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP, 
	CONSTRAINT pk_roles PRIMARY KEY (role_id), 
	CONSTRAINT uq_roles_code UNIQUE (code)
)ENGINE=InnoDB CHARSET=utf8mb4 COMMENT='Access roles that define what back-office users can do' COLLATE utf8mb4_unicode_ci;

CREATE TABLE social_links (
	social_link_id BIGINT UNSIGNED NOT NULL COMMENT 'Auto-increment primary key of the social link' AUTO_INCREMENT, 
	network ENUM('facebook','instagram','linkedin','x','youtube','tiktok','whatsapp') NOT NULL COMMENT 'Social network: facebook, instagram, linkedin, x, youtube, tiktok or whatsapp', 
	url VARCHAR(500) NOT NULL COMMENT 'Public URL of the profile on the social network', 
	sort_order INTEGER NOT NULL COMMENT 'Ascending display order' DEFAULT '0', 
	created_at DATETIME NOT NULL COMMENT 'Date and time when the record was created' DEFAULT CURRENT_TIMESTAMP, 
	updated_at DATETIME NOT NULL COMMENT 'Date and time when the record was last modified' DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP, 
	CONSTRAINT pk_social_links PRIMARY KEY (social_link_id), 
	CONSTRAINT uq_social_links_network UNIQUE (network)
)ENGINE=InnoDB CHARSET=utf8mb4 COMMENT='Social network profiles linked from the website footer' COLLATE utf8mb4_unicode_ci;

CREATE TABLE product_features (
	product_feature_id BIGINT UNSIGNED NOT NULL COMMENT 'Auto-increment primary key of the product feature' AUTO_INCREMENT, 
	product_id BIGINT UNSIGNED NOT NULL COMMENT 'Product that owns the feature (FK to products.product_id)', 
	title VARCHAR(150) NOT NULL COMMENT 'Short feature headline', 
	description VARCHAR(500) NOT NULL COMMENT 'Explanation of the benefit provided by the feature', 
	sort_order INTEGER NOT NULL COMMENT 'Ascending display order' DEFAULT '0', 
	created_at DATETIME NOT NULL COMMENT 'Date and time when the record was created' DEFAULT CURRENT_TIMESTAMP, 
	updated_at DATETIME NOT NULL COMMENT 'Date and time when the record was last modified' DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP, 
	CONSTRAINT pk_product_features PRIMARY KEY (product_feature_id), 
	CONSTRAINT fk_product_features_product_id_products FOREIGN KEY(product_id) REFERENCES products (product_id) ON DELETE CASCADE ON UPDATE CASCADE
)ENGINE=InnoDB CHARSET=utf8mb4 COMMENT='Feature bullet points listed for each product' COLLATE utf8mb4_unicode_ci;
CREATE INDEX ix_product_features_product_id ON product_features (product_id);

CREATE TABLE users (
	user_id BIGINT UNSIGNED NOT NULL COMMENT 'Auto-increment primary key of the user' AUTO_INCREMENT, 
	role_id BIGINT UNSIGNED NOT NULL COMMENT 'Role assigned to the user (FK to roles.role_id)', 
	full_name VARCHAR(150) NOT NULL COMMENT 'First and last name of the user', 
	email VARCHAR(190) NOT NULL COMMENT 'Unique lowercase email used to sign in', 
	password_hash VARCHAR(255) NOT NULL COMMENT 'Bcrypt hash of the user password (never the plain text)', 
	is_active BOOL NOT NULL COMMENT 'Whether the user is allowed to sign in (1) or is disabled (0)' DEFAULT true, 
	last_login_at DATETIME COMMENT 'Date and time of the last successful sign in', 
	created_at DATETIME NOT NULL COMMENT 'Date and time when the record was created' DEFAULT CURRENT_TIMESTAMP, 
	updated_at DATETIME NOT NULL COMMENT 'Date and time when the record was last modified' DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP, 
	CONSTRAINT pk_users PRIMARY KEY (user_id), 
	CONSTRAINT fk_users_role_id_roles FOREIGN KEY(role_id) REFERENCES roles (role_id) ON DELETE RESTRICT ON UPDATE CASCADE, 
	CONSTRAINT uq_users_email UNIQUE (email)
)ENGINE=InnoDB CHARSET=utf8mb4 COMMENT='Back-office users that can sign in to the admin panel' COLLATE utf8mb4_unicode_ci;
CREATE INDEX ix_users_role_id ON users (role_id);

CREATE TABLE contact_requests (
	contact_request_id BIGINT UNSIGNED NOT NULL COMMENT 'Auto-increment primary key of the contact request' AUTO_INCREMENT, 
	assigned_user_id BIGINT UNSIGNED COMMENT 'Back-office user responsible for following up (FK to users.user_id)', 
	full_name VARCHAR(150) NOT NULL COMMENT 'Name of the person who submitted the request', 
	company_name VARCHAR(150) COMMENT 'Optional company or business name of the requester', 
	email VARCHAR(190) NOT NULL COMMENT 'Email address used to reply to the requester', 
	phone VARCHAR(40) COMMENT 'Optional phone or WhatsApp number of the requester', 
	message TEXT NOT NULL COMMENT 'Process or problem the requester wants to improve', 
	locale ENUM('es','en') NOT NULL COMMENT 'Website language used when the request was submitted (es, en)' DEFAULT 'es', 
	status ENUM('new','contacted','qualified','won','lost') NOT NULL COMMENT 'Sales pipeline stage: new, contacted, qualified, won or lost' DEFAULT 'new', 
	internal_notes TEXT COMMENT 'Private notes written by the team, never shown to the requester', 
	privacy_consent_at DATETIME COMMENT 'UTC moment the requester authorized personal data processing under Chilean Law 19.628; NULL only for requests received before consent was collected', 
	created_at DATETIME NOT NULL COMMENT 'Date and time when the record was created' DEFAULT CURRENT_TIMESTAMP, 
	updated_at DATETIME NOT NULL COMMENT 'Date and time when the record was last modified' DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP, 
	CONSTRAINT pk_contact_requests PRIMARY KEY (contact_request_id), 
	CONSTRAINT fk_contact_requests_assigned_user_id_users FOREIGN KEY(assigned_user_id) REFERENCES users (user_id) ON DELETE SET NULL ON UPDATE CASCADE
)ENGINE=InnoDB CHARSET=utf8mb4 COMMENT='Diagnosis requests submitted from the public website contact form' COLLATE utf8mb4_unicode_ci;
CREATE INDEX ix_contact_requests_assigned_user_id ON contact_requests (assigned_user_id);
CREATE INDEX ix_contact_requests_email ON contact_requests (email);
CREATE INDEX ix_contact_requests_status ON contact_requests (status);

CREATE TABLE posts (
	post_id BIGINT UNSIGNED NOT NULL COMMENT 'Auto-increment primary key of the post' AUTO_INCREMENT, 
	author_user_id BIGINT UNSIGNED NOT NULL COMMENT 'User who wrote the post (FK to users.user_id)', 
	title VARCHAR(200) NOT NULL COMMENT 'Headline of the post', 
	slug VARCHAR(220) NOT NULL COMMENT 'Unique URL-friendly identifier of the post, generated from the title', 
	body MEDIUMTEXT NOT NULL COMMENT 'Sanitized HTML content written in the rich text editor', 
	cover_image_url VARCHAR(500) COMMENT 'Public URL of the post cover image', 
	keywords VARCHAR(500) NOT NULL COMMENT 'Comma-separated SEO keywords of the post' DEFAULT '', 
	created_at DATETIME NOT NULL COMMENT 'Date and time when the record was created' DEFAULT CURRENT_TIMESTAMP, 
	updated_at DATETIME NOT NULL COMMENT 'Date and time when the record was last modified' DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP, 
	CONSTRAINT pk_posts PRIMARY KEY (post_id), 
	CONSTRAINT fk_posts_author_user_id_users FOREIGN KEY(author_user_id) REFERENCES users (user_id) ON DELETE RESTRICT ON UPDATE CASCADE, 
	CONSTRAINT uq_posts_slug UNIQUE (slug)
)ENGINE=InnoDB CHARSET=utf8mb4 COMMENT='Blog articles published on the public website' COLLATE utf8mb4_unicode_ci;
CREATE INDEX ix_posts_author_user_id ON posts (author_user_id);

SET FOREIGN_KEY_CHECKS = 1;

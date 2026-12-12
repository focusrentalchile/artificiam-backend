-- Run on production MySQL (fixes public/posts 500)
ALTER TABLE posts
  ADD COLUMN cover_image_url VARCHAR(500) NULL
    COMMENT 'Public URL of the post cover image'
    AFTER body;

CREATE TABLE IF NOT EXISTS supplier_reviews (
    review_id SERIAL PRIMARY KEY,
    supplier_id INT NOT NULL REFERENCES suppliers(supplier_id) ON DELETE CASCADE,
    user_id INT REFERENCES users(user_id) ON DELETE SET NULL,
    quality INT NOT NULL CHECK (quality BETWEEN 1 AND 10),
    communication INT NOT NULL CHECK (communication BETWEEN 1 AND 5),
    comment TEXT,
    created_at TIMESTAMP DEFAULT NOW()
);

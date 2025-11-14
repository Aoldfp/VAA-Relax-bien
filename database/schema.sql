PRAGMA foreign_keys = ON;

-- Usuarios principales de la app (pantallas 7, 8, 9, 11, 17)
CREATE TABLE users (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    first_name      TEXT        NOT NULL,
    last_name       TEXT        NOT NULL,
    email           TEXT        NOT NULL UNIQUE,
    phone           TEXT,
    password_hash   TEXT        NOT NULL,
    avatar_url      TEXT,
    role            TEXT        NOT NULL DEFAULT 'traveler',
    created_at      DATETIME    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at      DATETIME    NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE user_settings (
    user_id             INTEGER PRIMARY KEY,
    language            TEXT    NOT NULL DEFAULT 'es-MX',
    currency            TEXT    NOT NULL DEFAULT 'MXN',
    theme               TEXT    NOT NULL DEFAULT 'light',
    notifications_email INTEGER NOT NULL DEFAULT 1,
    notifications_push  INTEGER NOT NULL DEFAULT 1,
    two_factor_enabled  INTEGER NOT NULL DEFAULT 0,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- Catálogo de destinos, hoteles o lugares (Pantallas 10, 14)
CREATE TABLE destinations (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    name            TEXT        NOT NULL,
    slug            TEXT        NOT NULL UNIQUE,
    description     TEXT,
    city            TEXT,
    country         TEXT,
    latitude        REAL,
    longitude       REAL,
    hero_image      TEXT,
    rating          REAL        DEFAULT 0,
    tags            TEXT,
    category        TEXT        NOT NULL DEFAULT 'general',
    created_at      DATETIME    NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE destination_media (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    destination_id  INTEGER     NOT NULL,
    media_type      TEXT        NOT NULL DEFAULT 'image',
    media_url       TEXT        NOT NULL,
    alt_text        TEXT,
    position        INTEGER     NOT NULL DEFAULT 0,
    FOREIGN KEY (destination_id) REFERENCES destinations(id) ON DELETE CASCADE
);

-- Experiencias / productos reservables (hoteles, tours, actividades)
CREATE TABLE experiences (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    destination_id  INTEGER,
    name            TEXT        NOT NULL,
    summary         TEXT,
    experience_type TEXT        NOT NULL CHECK (experience_type IN ('hotel','actividad','tour','evento')),
    duration_hours  REAL,
    capacity        INTEGER,
    base_price      NUMERIC     NOT NULL,
    currency        TEXT        NOT NULL DEFAULT 'MXN',
    image_url       TEXT,
    is_active       INTEGER     NOT NULL DEFAULT 1,
    FOREIGN KEY (destination_id) REFERENCES destinations(id) ON DELETE SET NULL
);

-- Reseñas (Pantalla 12)
CREATE TABLE reviews (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id         INTEGER     NOT NULL,
    destination_id  INTEGER,
    experience_id   INTEGER,
    rating          INTEGER     NOT NULL CHECK (rating BETWEEN 1 AND 5),
    title           TEXT,
    comment         TEXT,
    photo_url       TEXT,
    created_at      DATETIME    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (destination_id) REFERENCES destinations(id) ON DELETE SET NULL,
    FOREIGN KEY (experience_id) REFERENCES experiences(id) ON DELETE SET NULL
);

-- Favoritos / Mis lugares (Pantalla 14)
CREATE TABLE favorites (
    user_id         INTEGER NOT NULL,
    destination_id  INTEGER NOT NULL,
    created_at      DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (user_id, destination_id),
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (destination_id) REFERENCES destinations(id) ON DELETE CASCADE
);

-- Experiencias en Realidad Aumentada (Pantalla 13)
CREATE TABLE ar_assets (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    destination_id  INTEGER,
    experience_id   INTEGER,
    asset_path      TEXT    NOT NULL,
    preview_image   TEXT,
    description     TEXT,
    is_active       INTEGER NOT NULL DEFAULT 1,
    FOREIGN KEY (destination_id) REFERENCES destinations(id) ON DELETE SET NULL,
    FOREIGN KEY (experience_id) REFERENCES experiences(id) ON DELETE SET NULL
);

-- Compartidos (Pantalla 16)
CREATE TABLE shared_items (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id         INTEGER     NOT NULL,
    destination_id  INTEGER,
    experience_id   INTEGER,
    share_type      TEXT        NOT NULL DEFAULT 'foto',
    media_url       TEXT,
    caption         TEXT,
    visibility      TEXT        NOT NULL DEFAULT 'amigos',
    created_at      DATETIME    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (destination_id) REFERENCES destinations(id) ON DELETE SET NULL,
    FOREIGN KEY (experience_id) REFERENCES experiences(id) ON DELETE SET NULL
);

-- Reservas (Pantalla 15) / historial de compras
CREATE TABLE reservations (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id         INTEGER     NOT NULL,
    experience_id   INTEGER     NOT NULL,
    reservation_code TEXT       NOT NULL UNIQUE,
    start_date      DATETIME    NOT NULL,
    end_date        DATETIME,
    guests          INTEGER     NOT NULL DEFAULT 1,
    status          TEXT        NOT NULL DEFAULT 'pendiente' CHECK (status IN ('pendiente','pagado','cancelado','completado')),
    total_amount    NUMERIC     NOT NULL,
    currency        TEXT        NOT NULL DEFAULT 'MXN',
    notes           TEXT,
    created_at      DATETIME    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (experience_id) REFERENCES experiences(id) ON DELETE RESTRICT
);

CREATE TABLE reservation_payments (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    reservation_id  INTEGER     NOT NULL,
    payment_method  TEXT        NOT NULL,
    amount          NUMERIC     NOT NULL,
    status          TEXT        NOT NULL DEFAULT 'autorizado' CHECK (status IN ('autorizado','rechazado','reembolsado')),
    processed_at    DATETIME    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    reference_code  TEXT,
    FOREIGN KEY (reservation_id) REFERENCES reservations(id) ON DELETE CASCADE
);

-- Carrito / pantalla 18
CREATE TABLE cart_items (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id         INTEGER     NOT NULL,
    experience_id   INTEGER     NOT NULL,
    travel_date     DATETIME,
    quantity        INTEGER     NOT NULL DEFAULT 1,
    unit_price      NUMERIC     NOT NULL,
    currency        TEXT        NOT NULL DEFAULT 'MXN',
    status          TEXT        NOT NULL DEFAULT 'en_carrito',
    added_at        DATETIME    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (experience_id) REFERENCES experiences(id) ON DELETE RESTRICT
);

CREATE TABLE orders (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id         INTEGER     NOT NULL,
    order_number    TEXT        NOT NULL UNIQUE,
    status          TEXT        NOT NULL DEFAULT 'pendiente' CHECK (status IN ('pendiente','pagado','cancelado','reembolsado')),
    subtotal        NUMERIC     NOT NULL,
    discount_total  NUMERIC     NOT NULL DEFAULT 0,
    taxes_total     NUMERIC     NOT NULL DEFAULT 0,
    grand_total     NUMERIC     NOT NULL,
    currency        TEXT        NOT NULL DEFAULT 'MXN',
    created_at      DATETIME    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE order_items (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id        INTEGER     NOT NULL,
    reservation_id  INTEGER,
    experience_id   INTEGER     NOT NULL,
    quantity        INTEGER     NOT NULL DEFAULT 1,
    unit_price      NUMERIC     NOT NULL,
    currency        TEXT        NOT NULL DEFAULT 'MXN',
    FOREIGN KEY (order_id) REFERENCES orders(id) ON DELETE CASCADE,
    FOREIGN KEY (reservation_id) REFERENCES reservations(id) ON DELETE SET NULL,
    FOREIGN KEY (experience_id) REFERENCES experiences(id) ON DELETE RESTRICT
);

-- Cupones (Pantalla 20)
CREATE TABLE coupons (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    code            TEXT        NOT NULL UNIQUE,
    title           TEXT        NOT NULL,
    description     TEXT,
    discount_type   TEXT        NOT NULL CHECK (discount_type IN ('porcentaje','monto')),
    discount_value  NUMERIC     NOT NULL,
    min_total       NUMERIC     DEFAULT 0,
    valid_from      DATETIME    NOT NULL,
    valid_to        DATETIME    NOT NULL,
    usage_limit     INTEGER     DEFAULT 0,
    applies_to      TEXT        DEFAULT 'all'
);

CREATE TABLE user_coupons (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id         INTEGER     NOT NULL,
    coupon_id       INTEGER     NOT NULL,
    status          TEXT        NOT NULL DEFAULT 'disponible' CHECK (status IN ('disponible','usado','expirado')),
    assigned_at     DATETIME    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    used_at         DATETIME,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (coupon_id) REFERENCES coupons(id) ON DELETE CASCADE,
    UNIQUE(user_id, coupon_id)
);

CREATE TABLE coupon_applications (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    coupon_id       INTEGER     NOT NULL,
    order_id        INTEGER,
    reservation_id  INTEGER,
    discount_amount NUMERIC     NOT NULL,
    applied_at      DATETIME    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (coupon_id) REFERENCES coupons(id) ON DELETE CASCADE,
    FOREIGN KEY (order_id) REFERENCES orders(id) ON DELETE SET NULL,
    FOREIGN KEY (reservation_id) REFERENCES reservations(id) ON DELETE SET NULL
);

-- Centro de ayuda (Pantalla 19)
CREATE TABLE faqs (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    question        TEXT        NOT NULL,
    answer          TEXT        NOT NULL,
    category        TEXT        NOT NULL DEFAULT 'general',
    is_active       INTEGER     NOT NULL DEFAULT 1
);

CREATE TABLE support_topics (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    title           TEXT        NOT NULL,
    description     TEXT
);

CREATE TABLE support_tickets (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id         INTEGER     NOT NULL,
    topic_id        INTEGER,
    subject         TEXT        NOT NULL,
    status          TEXT        NOT NULL DEFAULT 'abierto' CHECK (status IN ('abierto','en_progreso','resuelto','cerrado')),
    priority        TEXT        NOT NULL DEFAULT 'normal',
    created_at      DATETIME    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (topic_id) REFERENCES support_topics(id) ON DELETE SET NULL
);

CREATE TABLE support_messages (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    ticket_id       INTEGER     NOT NULL,
    sender_type     TEXT        NOT NULL CHECK (sender_type IN ('usuario','agente')),
    message         TEXT        NOT NULL,
    attachment_url  TEXT,
    sent_at         DATETIME    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (ticket_id) REFERENCES support_tickets(id) ON DELETE CASCADE
);

-- Rutas rápidas para dashboard (Inicio del menú lateral)
CREATE VIEW vw_user_dashboard AS
SELECT
    u.id AS user_id,
    u.first_name || ' ' || u.last_name AS full_name,
    (SELECT COUNT(*) FROM reservations r WHERE r.user_id = u.id AND r.status IN ('pagado','pendiente')) AS active_reservations,
    (SELECT COUNT(*) FROM favorites f WHERE f.user_id = u.id) AS saved_places,
    (SELECT COUNT(*) FROM user_coupons uc WHERE uc.user_id = u.id AND uc.status = 'disponible') AS available_coupons
FROM users u;


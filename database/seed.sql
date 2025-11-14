PRAGMA foreign_keys = ON;

INSERT INTO users (first_name, last_name, email, phone, password_hash, avatar_url)
VALUES
('Adolfo', 'Pérez', 'adolfo@example.com', '+52 55 1234 5678', 'hashed-password', 'https://example.com/avatars/adolfo.png'),
('Valeria', 'Ríos', 'valeria@example.com', '+52 55 9876 5432', 'hashed-password', 'https://example.com/avatars/valeria.png');

INSERT INTO user_settings (user_id, language, currency, theme, notifications_email, notifications_push, two_factor_enabled)
VALUES
(1, 'es-MX', 'MXN', 'light', 1, 1, 0),
(2, 'es-MX', 'MXN', 'dark', 1, 0, 1);

INSERT INTO destinations (name, slug, description, city, country, hero_image, rating, tags, category)
VALUES
('Resort Bahía Serena', 'resort-bahia-serena', 'Todo incluido frente al mar.', 'Cancún', 'México', 'imagenes/resort_bahia.jpg', 4.8, 'spa,playa,lujo', 'hotel'),
('Aventura Paseo en Bici', 'aventura-paseo-bici', 'Recorre los mejores paisajes en Valle de Bravo.', 'Valle de Bravo', 'México', 'imagenes/bike_valle.jpg', 4.6, 'outdoor,familiar', 'tour'),
('Hotel Paraíso Boutique', 'hotel-paraiso-boutique', 'Experiencia solo adultos con alta cocina.', 'Tulum', 'México', 'imagenes/paraiso_boutique.jpg', 4.9, 'romance,gourmet', 'hotel');

INSERT INTO destination_media (destination_id, media_type, media_url, alt_text, position)
VALUES
(1, 'image', 'imagenes/resort_bahia_pool.jpg', 'Alberca principal', 1),
(1, 'image', 'imagenes/resort_bahia_spa.jpg', 'Spa', 2),
(2, 'image', 'imagenes/bike_valle_trail.jpg', 'Senderos', 1);

INSERT INTO experiences (destination_id, name, summary, experience_type, duration_hours, capacity, base_price, currency, image_url)
VALUES
(1, 'Suite Vista al Mar', 'Habitación premium con amenidades VAA Relax.', 'hotel', NULL, 4, 5200, 'MXN', 'imagenes/suite_mar.jpg'),
(1, 'Paquete Spa Serenity', 'Circuito de spa y masajes.', 'actividad', 3, 2, 1800, 'MXN', 'imagenes/spa_serenity.jpg'),
(2, 'Tour en Bicicleta Valle de Bravo', 'Recorrido guiado con miradores.', 'tour', 5, 12, 950, 'MXN', 'imagenes/tour_bici.jpg'),
(3, 'Cena Degustación Paraíso', 'Menú de 6 tiempos con chef invitado.', 'actividad', 2, 20, 2200, 'MXN', 'imagenes/cena_degustacion.jpg');

INSERT INTO ar_assets (destination_id, experience_id, asset_path, preview_image, description)
VALUES
(1, 1, 'ar/imagen1.glb', 'ar/previews/imagen1.jpg', 'Lobby del Resort Bahía Serena en AR'),
(2, 3, 'ar/imagen2.glb', 'ar/previews/imagen2.jpg', 'Recorrido en bici con puntos destacados'),
(3, 4, 'ar/imagen3.glb', 'ar/previews/imagen3.jpg', 'Montaje de cena gourmet');

INSERT INTO favorites (user_id, destination_id)
VALUES
(1, 1),
(1, 2),
(2, 3);

INSERT INTO reviews (user_id, destination_id, experience_id, rating, title, comment, photo_url)
VALUES
(1, 1, 1, 5, 'Experiencia inolvidable', 'El resort superó mis expectativas.', 'reseñas/resena1.jpg'),
(2, 2, 3, 4, 'Excelente tour', 'Las vistas son espectaculares.', 'reseñas/resena2.jpg');

INSERT INTO reservations (user_id, experience_id, reservation_code, start_date, end_date, guests, status, total_amount, currency, notes)
VALUES
(1, 1, 'VAA-RES-001', '2025-12-15', '2025-12-20', 2, 'pagado', 26000, 'MXN', 'Viaje aniversario'),
(1, 3, 'VAA-RES-002', '2025-11-01', '2025-11-01', 2, 'pendiente', 1900, 'MXN', NULL),
(2, 4, 'VAA-RES-003', '2025-08-10', '2025-08-10', 2, 'completado', 4400, 'MXN', 'Celebración especial');

INSERT INTO cart_items (user_id, experience_id, travel_date, quantity, unit_price, currency)
VALUES
(1, 2, '2025-12-16', 2, 1800, 'MXN'),
(2, 3, '2025-09-05', 2, 950, 'MXN');

INSERT INTO coupons (code, title, description, discount_type, discount_value, min_total, valid_from, valid_to, usage_limit, applies_to)
VALUES
('RELAX50', '50% ACTIVIDADES', 'Aplica en actividades acuáticas seleccionadas.', 'porcentaje', 50, 0, '2025-01-01', '2025-12-31', 0, 'actividades'),
('HOTEL20', '20% Reservas Hotel', 'Upgrade gratuito y 20% OFF en hoteles.', 'porcentaje', 20, 5000, '2025-02-01', '2025-11-30', 500, 'hotel'),
('VIP10', 'VIP 10% Global', 'Descuento permanente VIP.', 'porcentaje', 10, 0, '2024-01-01', '2026-01-01', 0, 'all');

INSERT INTO user_coupons (user_id, coupon_id, status)
VALUES
(1, 1, 'disponible'),
(1, 2, 'disponible'),
(1, 3, 'usado'),
(2, 3, 'disponible');

INSERT INTO faqs (question, answer, category)
VALUES
('¿Cómo puedo cambiar mi idioma?', 'Ingresa a Ajustes > Idioma para seleccionar tu preferencia.', 'configuracion'),
('¿Puedo compartir mis cupones?', 'Los cupones son personales y no pueden transferirse.', 'cupones');

INSERT INTO support_topics (title, description)
VALUES
('Pagos y reembolsos', 'Consultas relacionadas con cobros, reembolsos o comprobantes.'),
('Reservas', 'Cambios o aclaraciones de tus reservas.');

INSERT INTO support_tickets (user_id, topic_id, subject, status, priority)
VALUES
(1, 1, 'Duplicado en mi tarjeta', 'en_progreso', 'alta'),
(2, 2, 'Necesito cambiar fecha', 'abierto', 'normal');

INSERT INTO support_messages (ticket_id, sender_type, message)
VALUES
(1, 'usuario', 'Vi dos cargos en mi banco por la misma reserva.'),
(1, 'agente', 'Estamos revisando con el procesador; te daremos respuesta en 24h.'),
(2, 'usuario', 'Quiero mover mi tour una semana después.');


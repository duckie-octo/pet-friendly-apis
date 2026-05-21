-- ============================================
-- Seed Data: Pet-Friendly Airline Policies
-- ============================================

INSERT INTO airlines (name, in_cabin, cargo_hold, max_weight_lbs, max_weight_kg, fee_in_cabin, currency) VALUES
    ('American Airlines',   1, 1, 20, 9,  '$125–$200/each way',                           'USD'),
    ('Delta',               1, 1, 18, 8,  '$150–$200/each way',                           'USD'),
    ('United',              1, 1, 20, 9,  '$150/each way',                                'USD'),
    ('Southwest',           1, 0, 20, 9,  '$95/each way',                                 'USD'),
    ('JetBlue',             1, 0, 20, 9,  '$125/each way',                                'USD'),
    ('Air Canada',          1, 1, 22, 10, '$50–$118/each way',                            'CAD'),
    ('Lufthansa',           1, 1, 17, 8,  '€55–€200/each way',                            'EUR'),
    ('KLM',                 1, 1, 18, 8,  '€75 (Europe), €400 (intercontinental)/each way','EUR'),
    ('Air France',          1, 1, 17, 8,  '€70–€400/each way',                            'EUR'),
    ('Alaska Airlines',     1, 1, 20, 9,  '$100–$150/each way',                           'USD');

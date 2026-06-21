-- PlantCare AI — Demo data (reference)
-- Recommended way to seed: `python -m app.seed` (also creates a demo user).
-- This SQL is provided as an alternative manual seed of the knowledge base.

BEGIN;

INSERT INTO diseases (name, label, description, symptoms, causes, affected_plants,
    chemical_treatment, biological_treatment, prevention, severity)
VALUES
('Tomate - Mildiou (Late Blight)', 'Tomato___Late_blight',
 'Maladie cryptogamique causée par Phytophthora infestans, propagation très rapide par temps humide.',
 'Taches brunes huileuses, duvet blanc au revers des feuilles, pourriture des fruits.',
 'Phytophthora infestans, humidité élevée, 10-25°C.',
 'Tomate, Pomme de terre',
 'Fongicides cupriques, mancozèbe, chlorothalonil.',
 'Bouillie bordelaise, purin de prêle, Bacillus subtilis.',
 'Rotation, espacement, arrosage au pied, variétés résistantes.', 'Élevée'),
('Tomate - Alternariose (Early Blight)', 'Tomato___Early_blight',
 'Champignon Alternaria solani touchant les feuilles âgées.',
 'Taches concentriques en cible, jaunissement, défoliation.',
 'Alternaria solani, chaleur, stress hydrique.',
 'Tomate, Pomme de terre',
 'Mancozèbe, azoxystrobine, chlorothalonil.',
 'Bacillus subtilis, extrait de compost.',
 'Paillage, rotation, fertilisation équilibrée.', 'Modérée'),
('Tomate - Septoriose (Septoria Leaf Spot)', 'Tomato___Septoria_leaf_spot',
 'Maladie fongique Septoria lycopersici touchant le feuillage.',
 'Petites taches circulaires à centre gris, jaunissement, chute des feuilles.',
 'Septoria lycopersici, humidité, débris contaminés.',
 'Tomate',
 'Fongicides cupriques, chlorothalonil.',
 'Bouillie bordelaise, Bacillus subtilis.',
 'Arrosage au pied, aération, rotation.', 'Modérée'),
('Tomate - Oïdium (Powdery Mildew)', 'Tomato___Powdery_mildew',
 'Champignon formant un feutrage blanc poudreux.',
 'Feutrage blanc poudreux, jaunissement, dessèchement.',
 'Erysiphaceae, temps sec et chaud, humidité nocturne.',
 'Tomate, Courgette, Concombre, Vigne',
 'Soufre, myclobutanil.',
 'Soufre mouillable, bicarbonate de soude, lait dilué.',
 'Aération, éviter excès d''azote, variétés résistantes.', 'Modérée'),
('Tomate - Virus de l''enroulement jaune (TYLCV)', 'Tomato___Tomato_Yellow_Leaf_Curl_Virus',
 'Virus transmis par l''aleurode, fortes pertes de rendement.',
 'Enroulement et jaunissement, nanisme, chute des fleurs.',
 'Virus transmis par Bemisia tabaci.',
 'Tomate',
 'Insecticides systémiques (imidaclopride).',
 'Pièges jaunes, Encarsia formosa, savon noir.',
 'Filets anti-insectes, élimination des plants infectés.', 'Élevée'),
('Tomate - Plante saine', 'Tomato___healthy',
 'Plante saine, aucun signe de maladie.',
 'Feuillage vert vigoureux, croissance normale.',
 'Aucune.', 'Tomate',
 'Aucun traitement nécessaire.', 'Aucun traitement nécessaire.',
 'Maintenir les bonnes pratiques culturales.', 'Aucune'),
('Pomme de terre - Mildiou (Late Blight)', 'Potato___Late_blight',
 'Mildiou causé par Phytophthora infestans.',
 'Taches brun-noir, duvet blanchâtre, pourriture des tubercules.',
 'Phytophthora infestans, humidité, fraîcheur.',
 'Pomme de terre, Tomate',
 'Fongicides cupriques, mancozèbe, cymoxanil.',
 'Bouillie bordelaise, purin de prêle.',
 'Buttage, rotation, plants certifiés.', 'Élevée'),
('Pomme de terre - Alternariose (Early Blight)', 'Potato___Early_blight',
 'Alternariose Alternaria solani.',
 'Taches concentriques sur feuilles âgées, jaunissement.',
 'Alternaria solani, chaleur, stress hydrique.',
 'Pomme de terre, Tomate',
 'Mancozèbe, azoxystrobine.',
 'Bacillus subtilis, extrait de compost.',
 'Fertilisation équilibrée, irrigation maîtrisée, rotation.', 'Modérée'),
('Pomme de terre - Plante saine', 'Potato___healthy',
 'Plante saine.', 'Feuillage vert vigoureux.', 'Aucune.', 'Pomme de terre',
 'Aucun traitement nécessaire.', 'Aucun traitement nécessaire.',
 'Bonnes pratiques culturales.', 'Aucune'),
('Poivron - Tache bactérienne (Bacterial Spot)', 'Pepper__bell___Bacterial_spot',
 'Maladie bactérienne Xanthomonas campestris.',
 'Petites taches brunes humides sur feuilles et fruits.',
 'Xanthomonas, humidité, semences contaminées.',
 'Poivron, Piment, Tomate',
 'Produits cupriques.', 'Cuivre bio, rotation, semences saines.',
 'Semences certifiées, rotation.', 'Modérée'),
('Poivron - Plante saine', 'Pepper__bell___healthy',
 'Plant sain.', 'Feuillage vert sain.', 'Aucune.', 'Poivron',
 'Aucun traitement nécessaire.', 'Aucun traitement nécessaire.',
 'Bonnes pratiques culturales.', 'Aucune')
ON CONFLICT (name) DO NOTHING;

-- Example geo occurrences for the interactive map
INSERT INTO disease_occurrences (disease_id, region, latitude, longitude, frequency)
SELECT d.id, v.region, v.lat, v.lon, v.freq
FROM diseases d
JOIN (VALUES
    ('Tomate - Mildiou (Late Blight)', 'Île-de-France, France', 48.8566, 2.3522, 35),
    ('Tomate - Mildiou (Late Blight)', 'Andalousie, Espagne', 37.3891, -5.9845, 22),
    ('Tomate - Alternariose (Early Blight)', 'Toscane, Italie', 43.7711, 11.2486, 18),
    ('Pomme de terre - Mildiou (Late Blight)', 'Californie, USA', 36.7783, -119.4179, 27),
    ('Poivron - Tache bactérienne (Bacterial Spot)', 'Casablanca, Maroc', 33.5731, -7.5898, 14)
) AS v(name, region, lat, lon, freq) ON v.name = d.name
ON CONFLICT DO NOTHING;

COMMIT;

-- Food Label Compliance System - Database Seed
-- Run this after initial migration if needed

-- Create default admin user (password: Admin@123)
-- Note: This is handled by the /api/auth/demo-login endpoint

-- Default checklist rules are seeded via the API on first registration.
-- If you need to manually reset/insert them, use this script:

INSERT INTO checklist_rules (rule_key, rule_name, description, category, severity, regulation_ref, sort_order, is_active)
VALUES
  ('product_name',        'Product Name',                'The product must have a clearly visible product name',                          'mandatory',    'error',   'SLS 1: Section 3.1',                          1,  true),
  ('ingredients',         'Ingredients List',            'Complete list of ingredients in descending order by weight',                    'mandatory',    'error',   'SLS 1: Section 3.2',                          2,  true),
  ('expiry_date',         'Expiry / Best Before Date',   'Date of minimum durability must be clearly marked',                            'mandatory',    'error',   'SLS 1: Section 3.5',                          3,  true),
  ('manufacturing_date',  'Manufacturing Date',          'Date of manufacture or production must be stated',                             'mandatory',    'error',   'SLS 1: Section 3.5',                          4,  true),
  ('net_weight',          'Net Weight / Volume',         'Net quantity of contents in SI units',                                         'mandatory',    'error',   'SLS 1: Section 3.3',                          5,  true),
  ('manufacturer_name',   'Manufacturer Name',           'Name of manufacturer, packer or distributor',                                  'mandatory',    'error',   'SLS 1: Section 3.4',                          6,  true),
  ('manufacturer_address','Manufacturer Address',        'Complete address of manufacturer',                                             'mandatory',    'error',   'SLS 1: Section 3.4',                          7,  true),
  ('nutrition_facts',     'Nutrition Information Panel', 'Nutrition facts table with energy, protein, fat, carbohydrates',               'mandatory',    'error',   'Food (Labelling) Reg. 2005',                  8,  true),
  ('barcode',             'Barcode',                     'Valid EAN-13 or EAN-8 barcode',                                                'recommended',  'warning', 'Trade standards',                             9,  true),
  ('batch_number',        'Batch / Lot Number',          'Batch or lot identification code for traceability',                            'mandatory',    'warning', 'SLS 1: Section 3.6',                          10, true),
  ('sinhala_language',    'Sinhala Language',            'Label must contain Sinhala text (trilingual requirement)',                     'mandatory',    'error',   'Food (Labelling) Reg. 2005 - Trilingual',     11, true),
  ('tamil_language',      'Tamil Language',              'Label must contain Tamil text (trilingual requirement)',                       'mandatory',    'error',   'Food (Labelling) Reg. 2005 - Trilingual',     12, true),
  ('english_language',    'English Language',            'Label must contain English text',                                              'mandatory',    'error',   'Food (Labelling) Reg. 2005 - Trilingual',     13, true),
  ('warnings',            'Allergen Warnings',           'Allergen and warning declarations where applicable',                          'recommended',  'warning', 'SLS allergen labeling',                       14, true),
  ('storage_instructions','Storage Instructions',        'Storage conditions and instructions (cool/dry/refrigerate)',                   'recommended',  'info',    'Best practice',                               15, true)
ON CONFLICT (rule_key) DO NOTHING;

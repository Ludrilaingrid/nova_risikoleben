CREATE TABLE IF NOT EXISTS policen_risikoleben (
vertrags_id INT PRIMARY KEY,
kunden_id INT NOT NULL,
eintrittsalter INT NOT NULL,
vertragsbeginn DATE NOT NULL,
laufzeit INT NOT NULL,
vertragsstatus VARCHAR(30) NOT NULL,
versicherungssumme DECIMAL(15,2) NOT NULL,
beitrag DECIMAL(12,2) NOT NULL,
geschlecht VARCHAR(20) NOT NULL,
raucherstatus BOOL NOT NULL,
beitragszahlungsdauer INT NOT NULL,
zahlungsweise VARCHAR(20) NOT NULL,
leistungsverlauf VARCHAR(20) NOT NULL,

FOREIGN KEY (kunden_id) REFERENCES kunden(kunden_id),

CHECK (eintrittsalter >= 18 AND eintrittsalter + laufzeit <=80),
CHECK (laufzeit > 0),
CHECK (versicherungssumme > 0),
CHECK (beitrag > 0),
CHECK (beitragszahlungsdauer >= 0),
CHECK (beitragszahlungsdauer <= laufzeit),

CHECK (vertragsstatus IN (
    'aktiv', 'storniert', 'abgelaufen', 'leistungsfall'
)),

CHECK (zahlungsweise IN (
    'einmalig', 'monatlich', 'vierteljaehrlich',
    'halbjaehrlich', 'jaehrlich'
)),

CHECK (leistungsverlauf IN (
    'konstant', 'steigend', 'fallend'
)),

CHECK ((zahlungsweise = 'einmalig') = (beitragszahlungsdauer = 0
)),

CHECK (geschlecht IN (
'männlich', 'weiblich'
))

);
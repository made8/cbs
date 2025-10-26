# CPI-analyse – CBS OData (Python)

Dit project haalt consumentenprijsindex (CPI)-data op van het CBS via de OData API, filtert deze op specifieke bestedingscategorieën en berekent kwartaalgemiddelden, indexcijfers en kwartaalmutaties.  
De resultaten worden zowel gevisualiseerd in grafieken als opgeslagen in een lokale SQLite-database.

---

## Functionaliteit

Het script voert de volgende stappen uit:

1. **Data ophalen**
   - De dataset wordt ingeladen via `cbsodata.get_data('83132NED')`.
   - De relevante kolommen (`Bestedingscategorieen`, `Perioden`, `JaarmutatieCPI_1`) worden geselecteerd.

2. **Filtering**
   - Alleen de categorieën:
     - `043000` → Onderhoud en reparatie van de woning  
     - `051000` → Meubelen, stoffering en decoratie  
     worden meegenomen.
   - Jaarwaarden (zoals `2016`) worden uitgesloten; alleen maanddata wordt gebruikt.

3. **Transformatie**
   - De kolom `Perioden` wordt gesplitst in `Jaar` en `Maand`.
   - Op basis van de maand wordt een kwartaal (`Kwartaal`) bepaald.
   - Er wordt een samengestelde code `JaarKwartaal` toegevoegd voor filtering.

4. **Berekeningen**
   - Per bestedingscategorie en kwartaal wordt het gemiddelde van de CPI-mutatie berekend.
   - Vervolgens worden:
     - **Indexcijfers** berekend met een basis van 100 in het jaar voorgaande het eerste jaar in de dataset.
     - **Kwartaalmutaties** berekend t.o.v. het vorige kwartaal.

5. **Periodefilter**
   - De gebruiker stelt de periode in via:
     ```python
     from_year = 2020
     from_quarter = 1
     till_year = 2025
     till_quarter = 4
     ```
   - Alleen kwartalen binnen en inclusief deze grenzen worden geanalyseerd.

6. **Visualisaties**
   - Twee grafieken worden gegenereerd:
     - `indexcijfer_per_kwartaal.png`
     - `kwartaalmutatie_per_kwartaal.png`
   - Beide tonen de trend per bestedingscategorie.

7. **Databaseopslag**
   - De resultaten worden opgeslagen in een lokale SQLite-database:
     ```
     cbs_index.db
     ```
   - De tabel heet `quarterly_index`.

---

## Benodigde packages

Installeer de vereiste libraries met:

```bash
pip install pandas matplotlib seaborn cbsodata sqlite3
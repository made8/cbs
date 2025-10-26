#Imports
import pandas as pd
import cbsodata
import matplotlib.pyplot as plt
import seaborn as sns
import sqlite3

# FUNCTIES
# Bereken index per kwartaal per bestedingscategorie.
def calc_index(bestedingscategorie):
    bestedingscategorie = bestedingscategorie.sort_values(['Jaar', 'Kwartaal']).reset_index(drop=True)
    index = []
    for i, row in bestedingscategorie.iterrows():
        if i < 4:
            # Eerste waarneming in de selectie gaat uit van 100 in voorgaande jaar (voorgaande jaar is basisjaar).
            val = 100 * (1 + row['JaarmutatieCPI_1']/100)
        else:
            # Cumulatief: vorige index * (1 + huidige jaarmutatie)
            val = index[-4] * (1 + row['JaarmutatieCPI_1']/100)
        index.append(val)
    bestedingscategorie['Indexcijfer'] = index
    bestedingscategorie['Kwartaalmutatie'] = bestedingscategorie['Indexcijfer'].pct_change() * 100
    bestedingscategorie['Kwartaalmutatie'] = bestedingscategorie['Kwartaalmutatie'].fillna(0)
    return bestedingscategorie

# Selectie en aggregatie dataset
def verslagperiode(selectie, from_year, from_quarter, till_year, till_quarter):
    # Maak een numerieke kwartaalcode, bijv. 2016 1 -> 20161
    selectie['JaarKwartaal'] = selectie['Jaar'].astype(int) * 10 + selectie['Kwartaal'].astype(int)
    
    # Bepaal de van-tot code
    from_code = from_year * 10 + from_quarter
    till_code = till_year * 10 + till_quarter
    
    # Filter op de periode
    filtered = selectie[(selectie['JaarKwartaal'] >= from_code) & (selectie['JaarKwartaal'] <= till_code)]

    # Bepalen gemiddelde CPI per kwartaal per Bestedingscategorie
    quarterly_avg = filtered.groupby(['Bestedingscategorieen', 'Jaar', 'Kwartaal', 'JaarKwartaal'])['JaarmutatieCPI_1'].mean().reset_index()

    # Per bestedingscategorie de jaar op jaar CPI bepalen.
    quarterly_avg = quarterly_avg.groupby('Bestedingscategorieen', group_keys=False)[['Bestedingscategorieen','Jaar', 'Kwartaal', 'JaarKwartaal','JaarmutatieCPI_1']].apply(calc_index)
    
    # Toevoegen leesbare kolom & sorteren.
    quarterly_avg['Perioden'] = (quarterly_avg['Jaar'].astype(str) + '-Q' + quarterly_avg['Kwartaal'].astype(str)) 
    return quarterly_avg.sort_values(['JaarKwartaal'])

# Tonen CBS tabellen
toc = pd.DataFrame(cbsodata.get_table_list())
cpi_tabellen = toc[toc['Title'].str.contains('CPI')]
print("Datasets met 'CPI' in de titel:")
print(cpi_tabellen[['Identifier', 'Title', 'ShortDescription']])

# Mogelijke bestedingscategorieen tonen
cpi_2015_dataset = pd.DataFrame(cbsodata.get_data('83132NED'))
print("Unieke bestedingscategorien in dataset 83132NED:")
print(cpi_2015_dataset['Bestedingscategorieen'].unique())

#Selecteer de catgegorieën:
# - 043000 Onderhoud en rep. van de woning
# - 051000 Meubelen, stoffering en decoratie
selectie = cpi_2015_dataset[cpi_2015_dataset['Bestedingscategorieen'].astype(str).str.match(r'^(051000|043000)')]
selectie = selectie[['Bestedingscategorieen', 'Perioden', 'JaarmutatieCPI_1']]
# Filter de records betreffende een volledig jaar
selectie = selectie[~selectie['Perioden'].str.fullmatch(r'\d{4}')].copy()
# Splits Perioden naar kolommen Jaar en Maand
selectie[['Jaar', 'Maand']] = selectie['Perioden'].str.split(' ', expand=True)
# Mapping van maand naar Kwartaal
maand_to_kwartaal = {
    'januari': '1', 'februari': '1', 'maart': '1',
    'april': '2', 'mei': '2', 'juni': '2',
    'juli': '3', 'augustus': '3', 'september': '3',
    'oktober': '4', 'november': '4', 'december': '4'
}
# Voeg een kwartaalkolom toe adhv mapping
selectie['Kwartaal'] = selectie['Maand'].map(maand_to_kwartaal)

# Inputparameters:
from_year = 2020
from_quarter = 1
till_year = 2025
till_quarter = 4
# Functieaanroep om kwartaalmutatie te berekenen adhv input parameters.
quarterly_avg = verslagperiode(selectie, from_year, from_quarter, till_year, till_quarter)

# Plot Indexcijfer per kwartaal
plt.figure(figsize=(10,6))
sns.lineplot(data=quarterly_avg, x='Perioden', y='Indexcijfer', hue = 'Bestedingscategorieen')
plt.title('Indexcijfer per kwartaal')
plt.xticks(rotation=90)
plt.savefig("indexcijfer_per_kwartaal.png", dpi=300)
plt.show()

# Plot Kwartaalmutatie per kwartaal
plt.figure(figsize=(10,6))
sns.lineplot(data=quarterly_avg, x='Perioden', y='Kwartaalmutatie', hue = 'Bestedingscategorieen')
plt.title('Kwartaalmutatie per kwartaal (%)')
plt.xticks(rotation=90)
plt.savefig("kwartaalmutatie_per_kwartaal.png", dpi=300)
plt.show()


# Maak database
conn = sqlite3.connect('cbs.db')

# Sla DataFrame op als een tabel
quarterly_avg.to_sql('quarterly_avg', conn, if_exists='replace', index=False)

query = """
SELECT Jaar, Kwartaal, Bestedingscategorieen, Indexcijfer, Kwartaalmutatie
FROM quarterly_avg
WHERE Bestedingscategorieen LIKE '043000%'  -- Enkel Onderhoud en reparatie van de woning
ORDER BY Jaar, Kwartaal
"""
# Query resultaat naar een DataFrame
df = pd.read_sql_query(query, conn)
print(df)
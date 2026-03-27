import numpy as np
import pandas as pd
import geopandas as gpd
import requests
import webbrowser
import os

tract_shp = gpd.read_file('tl_2020_39_tract.zip')

with open('census_api_key.txt') as key:
    api_key=key.read().strip()

data_url = f'https://api.census.gov/data/2020/dec/dhc?get=group(P1)&ucgid=pseudo(0500000US39049$1400000)'

response = requests.get(data_url)

data = response.json()
df = (pd.DataFrame(data = data[1:], columns = data[0]) 
        .rename(columns = {'GEO_ID' : 'ID',
                           'NAME' : 'tract_name',
                           'P1_001N' : 'population',
                           'ucgid' : 'fips'
                           })).assign(ID = lambda x: x['ID'].str[9:])

df[['population']] = df[['population']].apply(pd.to_numeric)
tract_shp['population'] = df[['population']]
print(tract_shp.head()) 
tract_shp = tract_shp[tract_shp['COUNTYFP'] == '049']
cbus_map = (tract_shp.merge(df, how = 'left', left_on = 'GEOID', right_on = 'ID')
                    .rename(columns = {'tract_name' : 'tract_number',
                                       'population' : 'tract_population'}))
cbus_map['ALAND'] = cbus_map['ALAND']/1000000
cbus_map['pop_density'] = round(cbus_map['population_y']/cbus_map['ALAND'],1)
print(cbus_map.head())

m = cbus_map.explore(column ='pop_density')

m.save('my_map.html')

webbrowser.open('file://' + os.path.realpath('my_map.html'))



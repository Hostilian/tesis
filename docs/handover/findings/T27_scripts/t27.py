import csv, sys
src = sys.argv[1]; out = sys.argv[2]
years = list(range(2018, 2026))
edia_perm = {2017:42837,2018:59172,2019:69692,2020:79321,2021:84305,2022:90007,2023:94603,2024:97053,2025:98162}
edia_ann  = {2017:19504,2018:19504,2019:18890,2020:18592,2021:17958,2022:19374,2023:20614,2024:19508,2025:15191}
first_ed = {2017:'2022',2018:'2022',2019:'2022',2020:'2022',2021:'2022',2022:'2022',2023:'2023',2024:'2024',2025:'2025'}
ed2021 = {2017:55113,2018:64378,2019:75111,2020:84648,2021:95680}
rows = list(csv.DictReader(open(src)))
groups = {'all':lambda r:True,'new':lambda r:r['cos_group'].startswith('new'),'already':lambda r:r['cos_group'].startswith('already')}
cross = {g:{y:0.0 for y in years[1:]} for g in groups}
tot = {g:0.0 for g in groups}
for r in rows:
    for g,f in groups.items():
        if f(r):
            tot[g]+=float(r['area_ha'])
            fy=r['first_cross_year']
            if fy and fy.isdigit(): cross[g][int(fy)]+=float(r['area_ha'])
print({g:round(v,1) for g,v in tot.items()}, set(r['cos_group'] for r in rows))
edia_total = edia_perm[2025]-edia_perm[2018]
w = csv.writer(open(out,'w',newline=''))
w.writerow(['year','edia_permanent_ha','edia_annual_ha','edia_permanent_share','edia_source_edition','edia_2021_edition_permanent_ha_superseded',
 'edia_perm_increment_ha','edia_cum_frac_of_2018_2025_change',
 't20_all_first_cross_ha','t20_all_cum_ha','t20_all_cum_frac_of_box_total',
 't20_newpc_first_cross_ha','t20_newpc_cum_frac','t20_alreadypc_first_cross_ha','t20_alreadypc_cum_frac',
 't20_all_scaled_to_edia_ha'])
cum={g:0.0 for g in groups}
for y in [2017]+years:
    inc = '' if y==2017 else edia_perm[y]-edia_perm[y-1]
    ec = '' if y<2018 else round((edia_perm[y]-edia_perm[2018])/edia_total,4)
    t={}
    for g in groups:
        c = cross[g].get(y,0.0) if y>2018 else (0.0 if y==2018 else '')
        if c!='': cum[g]+=c
        t[g]=(round(c,1) if c!='' else '', round(cum[g],1) if c!='' else '', round(cum[g]/tot[g],4) if c!='' else '')
    sh = round(edia_perm[y]/(edia_perm[y]+edia_ann[y]),4)
    scaled = '' if y<2018 else round(cum['all']/tot['all']*edia_total)
    w.writerow([y,edia_perm[y],edia_ann[y],sh,first_ed[y],ed2021.get(y,''),inc,ec,*t['all'],t['new'][0],t['new'][2],t['already'][0],t['already'][2],scaled])

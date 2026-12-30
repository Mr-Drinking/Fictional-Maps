"""The six federal states share one exterior. The map's old AH key is retained."""
from collections import defaultdict
import shapely
from shapely.geometry import LineString
from shapely.ops import polygonize

# Short label -> official name, seat. All six are drawn in the one national colour.
STATES={
    '奥地利': ('奥地利大公国','维也纳'),
    '匈牙利': ('匈牙利王国','布达佩斯'),
    '波希米亚': ('波希米亚王国','布拉格'),
    '加利西亚': ('加利西亚与洛多梅里亚王国','伦贝格'),
    '克罗地亚': ('克罗地亚王国','萨格勒布'),
    '威尼托': ('威尼西亚王国','威尼斯'),
}

def province_groups(provinces):
    # Match whole base-map regions, with Prekmurje retained by Hungary. The south of South Tyrol, that is the
    # Trentino with the two provinces Alto_Adige_4 and _5 of the base map, belongs to Venetia; Bozen stays Austrian.
    regions={
        '奥地利':'Niederösterreich Oberösterreich Steiermark_Kärnten Tyrol Vorarlberg Alto_Adige North_Slovenia Ljubljana Litorale Istria',
        '匈牙利':'Eastern_Slovakia Western_Slovakia Southern_Slovakia Podkarpatská_Rus Northern_Hungary Tiszántúl North_Transdanubia South_Transdanubia Bács_Kiskun North_Transylvania Transylvania Crisana Banat West_Banat Backa Burgenland North_Slovenia_1',
        '波希米亚':'Bohemia Moravia North_Sudetenland South_Sudetenland Czeské_Slezsko Tešínsko',
        '加利西亚':'Kraków Lwów Stanisławów Bucovina',
        '克罗地亚':'Croatia Dalmatia Zara',
        '威尼托':'Veneto Trentino Alto_Adige_4 Alto_Adige_5',
    }
    owner={region:name for name,group in regions.items() for region in group.split()}
    result={name:[] for name in STATES}
    for key in provinces:
        name=owner.get(key) or owner.get(key.rsplit('_',1)[0])
        if name: result[name].append(key)
    return result

def areas(F,provinces):
    """Close the stored borders on the same .001 grid used by the geometry pipeline."""
    land=F['G']['AH']
    edges=[LineString(L) for n,o,L in F['dep'] if o=='AH']
    network=shapely.union_all([land.boundary,*edges],grid_size=.001)
    groups=province_groups(provinces)
    parts=defaultdict(list)
    for p in polygonize(network):
        q=p.representative_point()
        if not land.contains(q): continue  # Lake Balaton
        name=next(n for n,keys in groups.items() if any(provinces[k].covers(q) for k in keys))
        parts[name].append(p)
    return {n:shapely.union_all(parts[n]) for n in STATES}

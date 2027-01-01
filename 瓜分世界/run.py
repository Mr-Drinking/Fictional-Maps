"""瓜分世界：由 source/ 与 data/ 生成地图。

  pip install -r requirements.txt
  python3 run.py svg              生成 瓜分世界.svg
  python3 run.py check            查标注体例：每个政权恰有一座带星的首府，本土内部不标地区名，“某属”都有理由
  python3 run.py png [全图|美洲|欧洲非洲|亚洲大洋洲]
                                  导出 PNG 到 out/（要装 rsvg-convert；四张一起约十五分钟）
  python3 run.py preview 1060 150 1200 270 10
                                  快速看一块国界：左、上、右、下（地图坐标）与放大倍数
  python3 run.py fetch [geo] [chgis] [fonts]
                                  下载底图资料；没有 Shanggu Serif 字体时加 fonts
  python3 run.py geometry         从头重算国界，写回 data/geometry.json（先 fetch）
  python3 run.py jingjin          只重划京津五国共管区，写回 data/geometry.json
  python3 run.py islands          只重划各处小岛、西属美洲的分界、非洲的战前界线、美墨边界、巴统、伊德尔与奥利文萨，写回 data/geometry.json
  python3 run.py midasia          只重划波斯、希瓦、布哈拉、卡拉特的分界，写回 data/geometry.json
  python3 run.py arabia           只重划阿拉伯各国的分界，写回 data/geometry.json
  python3 run.py yangtze          只做长江下游的英日互换（苏北、宁波舟山、赣州一带）与上海的英日分界，写回 data/geometry.json（先 fetch）
  python3 run.py malaya           只重划马来亚的北界，写回 data/geometry.json（先 fetch）
  python3 run.py ladakh           只重划尼泊尔以西的印藏界线（底图在拉达克、斯比提一带画偏了），写回 data/geometry.json（先 fetch）
  python3 run.py ireland          只重划爱尔兰自治领与北爱尔兰的分界，写回 data/geometry.json（先 fetch）
  python3 run.py fareast          只重画东经 147 度以东的俄国远东（底图在这一带画歪了），写回 data/geometry.json（先 fetch）
  python3 run.py south            只重画南美南部、澳大利亚、新西兰与凯尔盖朗（底图在这几处画走了样、挪了纬度），写回 data/geometry.json（先 fetch）
  python3 run.py jpisles          只重画南西诸岛（奄美以南）与小笠原、硫黄诸岛（底图画走了样），写回 data/geometry.json（先 fetch）
  python3 run.py arctic           重做底图北缘以外的陆地，写回 data/arctic.json（先 fetch）

要改什么，去哪里改：
  标注体例：哪些地方上图、哪里是首府、什么时候写“某属”    tools/polities.py
  国名、附属国标注的位置和字号    tools/labels.py（新加、挪过的，海岛名在文末），data/label_fit.json（其余）
  大奥地利六邦的范围与邦府        tools/austria.py（改范围后需重算国界）
  译名                            tools/oldnames.py
  法属印度支那联邦的各主体及其首府  tools/polities.py 的 INDOCHINA；境内其余城市在 tools/towns.py 的 KIND_T
  城市：增减、坐标、星或圆点      tools/towns.py（印度飞地也在这里，改后需重算国界）；共管城市在 tools/townmarks.py
  京津五国共管区：走向、宽度      tools/jingjin.py（改后跑 jingjin）
  各等级的符号大小、字号、字重    tools/towns.py 的 RANK（一级一行，别处不另设；地方太挤的小岛用小号，列在 SMALL_AT）
  填空的省会与普通城市            tools/towns.py 的 MORE（按次序找空位，放不下的在 run.py svg 时列出）；规则在 tools/fill.py
  加勒比、小巽他各岛的归属，西属美洲的分界（墨西哥与中美洲之间在内），非洲几处没有大战就不会改的界线，卡萨曼萨与澳门的对换，苏伊士运河，美国与墨西哥的边界（格兰德河、北纬 32°22′、希拉河），桑给巴尔与伊奥尼亚群岛、巴统、伊德尔、奥利文萨归谁  tools/islands.py（改后跑 islands）；小岛的符号与题字在 tools/towns.py 的 HANDSET
  波斯三家的分界、希瓦、布哈拉、卡拉特  tools/midasia.py（改后跑 midasia）
  英奥在阿拉伯的分界，科威特、哈伊勒、内志、也门、卡塔尔  tools/arabia.py（改后跑 arabia）
  苏北、江浦六合、宁波舟山、赣州一带归谁，长江与黄浦江上的英日分界  tools/yangtze.py（界线取自府界和河道，不手描；改换地范围后跑 geometry，只改黄浦江跑 yangtze）
  马来亚的北界（北大年一带与沙敦归马来亚）  tools/malaya.py（取府界，不手描；改后跑 malaya）
  尼泊尔以西的印藏界线（拉达克、斯比提）  tools/ladakh.py（取 1911 年西藏省界，不手描；改后跑 ladakh）
  爱尔兰自治领与北爱尔兰的分界    tools/ireland.py（取今天的国界，即北部六郡的郡界，不手描；改后跑 ireland）
  香港一块（粤东北、桂北与赣州一带，中间不画界线）  tools/geom5.py 的 NM 与 tools/yangtze.py
  海洋名称的位置与字体（左斜宋）  tools/seanames.py
  国家颜色                        tools/colors.py
  国界、邦界属地界、境内界河的粗细  tools/build1.py 的 KEY_W、BAND_O、DEP_*、RIN_*（国界须重于境内各线）；图例的样子在 tools/build3.py
  图例、年份、航线、说明文字      tools/build3.py；图例上十五国按国力排，竖着读，次序在 KEYORDER，改了次序列宽自动重排
  新大陆下移到原纬度、画幅高度    tools/shift.py（最后一步；各工具和数据里的坐标仍是底图坐标，美洲在其中偏北）
  北极一带与阿拉斯加西端的补画    tools/arctic.py（改后跑 arctic）
  南美南部、澳大利亚、新西兰等处的重画    tools/south.py（改后跑 south）
  南西诸岛、小笠原的重画与放大倍数  tools/jpisles.py（改后跑 jpisles）
  分歧点与世界观                  世界观与分歧点.md；写成文章的一篇是 威海卫交还前夜.md；图内说明开头的摘要在 tools/build3.py，三处一起改
  国界、附属界、河界              data/geometry.json 直接改点；或改 tools/geom5.py（1938 年版的改动）、
                                  tools/china.py（中国）、tools/balkans.py（巴尔干）后跑 geometry
城市名的摆放是自动排的（tools/place.py），改了标注或城市之后，附近的字可能跟着挪。
"""
import sys,os,subprocess
HERE=os.path.dirname(os.path.abspath(__file__)); T=os.path.join(HERE,'tools')
def do(name,*a):
    print('---',name,*a,flush=True); subprocess.run([sys.executable,os.path.join(T,name+'.py'),*a],check=True)
STEPS=dict(fareast=['fareast'],south=['south'],jpisles=['jpisles'],arctic=['arctic'],svg=['build3'],check=['check'],png=['png'],preview=['preview'],fetch=['fetch'],islands=['islands'],jingjin=['jingjin'],midasia=['midasia'],arabia=['arabia'],yangtze=['yangtze'],malaya=['malaya'],ladakh=['ladakh'],ireland=['ireland'],geometry=['geometry'])
if __name__=='__main__':
    if len(sys.argv)<2 or sys.argv[1] not in STEPS: print(__doc__); sys.exit(0 if len(sys.argv)<2 else 2)
    for s in STEPS[sys.argv[1]]: do(s,*sys.argv[2:])

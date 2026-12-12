"""English versions of the bundled DB content (추천관광지, 대표상품, 가게, 장소공유 기본 장소).

seed_english() puts any that are not stored yet into i18n_text once at startup; after that the admin
pages own them (their English fields), so edits are never overwritten.
"""
from . import db as dbmod
from .i18n import seed_texts

ATTRACTIONS = {
    "prague_castle": {"name": "Prague Castle",
        "description": "The world's largest castle complex, growing since the 9th century. St. Vitus Cathedral, the Old Royal Palace and Golden Lane are all inside, and the view over the city from the walls is superb.",
        "transit": "Tram 22 or 23 to Pražský hrad, then 5 minutes on foot (or a 15-minute uphill walk from Malostranská, metro line A)",
        "hours": "Castle grounds 06:00–22:00 · Interiors 09:00–17:00 (until 16:00 from November to March)"},
    "old_town_square": {"name": "Old Town Square & Astronomical Clock",
        "description": "The heart of Prague. On the 1410 Astronomical Clock the Twelve Apostles appear every hour on the hour, and the Church of Our Lady before Týn and St. Nicholas Church frame the square.",
        "transit": "5 minutes on foot from Staroměstská (metro A) or Můstek (metro A/B)",
        "hours": "Square open 24 hours · Clock show on the hour 09:00–23:00 · Old Town Hall tower about 09:00–21:00"},
    "charles_bridge": {"name": "Charles Bridge",
        "description": "The stone bridge over the Vltava begun in 1357, lined with 30 statues of saints. The view of Prague Castle from the bridge is beautiful; early morning and sunset are the least crowded times.",
        "transit": "Tram 2, 17 or 18 to Karlovy lázně, or 5 minutes on foot from Staroměstská (metro A)",
        "hours": "Bridge open 24 hours · Old Town Bridge Tower viewpoint about 10:00–22:00"},
    "tyn_church": {"name": "Church of Our Lady before Týn",
        "description": "The Gothic church whose twin 80 m spires rise over the east side of Old Town Square. Its fairy-tale towers are one of Prague's symbols.",
        "transit": "5 minutes on foot from Staroměstská (metro A), on the east side of Old Town Square",
        "hours": "Usually open in the daytime Tuesday–Sunday, closed Mondays · Limited access during Mass"},
    "strahov": {"name": "Strahov Monastery",
        "description": "A monastery founded in 1143. Its baroque library (the Theological and Philosophical Halls) with painted ceilings and the gilded basilica are the highlights. It pairs well with a visit to Prague Castle.",
        "transit": "5 minutes on foot from Pohořelec (tram 22 or 23)",
        "hours": "Library 09:00–12:00 and 13:00–17:00"},
    "vysehrad": {"name": "Vyšehrad",
        "description": "The hilltop fortress where Prague's legends begin. It has the Basilica of St. Peter and St. Paul, the cemetery where Smetana and Dvořák rest, and great views of the Vltava from the walls. Few tourists, so it is a calm place for a walk.",
        "transit": "10 minutes on foot from Vyšehrad (metro C)",
        "hours": "Fortress grounds always open · Basilica of St. Peter and St. Paul about 10:00–18:00"},
    "josefov": {"name": "Jewish Quarter",
        "description": "Home to one of Europe's oldest Jewish cemeteries and six synagogues. The wall of victims' names in the Pinkas Synagogue is deeply moving.",
        "transit": "5 minutes on foot from Staroměstská (metro A)",
        "hours": "Jewish Museum about 09:00–18:00 (until 16:30 in winter) · Closed on Saturdays and Jewish holidays"},
    "hluboka": {"name": "Hluboká Castle",
        "description": "The 'swan castle' with beautiful white neo-Gothic walls. Its hunting-trophy rooms, stained-glass stair windows and large gardens are worth seeing, and it is an easy stop on the way to Český Krumlov.",
        "transit": "About 20 minutes by bus from České Budějovice (about 2.5 hours from Prague)",
        "hours": "April–October usually Tuesday–Sunday 09:00–17:00 · Varies by season, check before you go"},
    "sedlec": {"name": "Sedlec Ossuary (Kutná Hora)",
        "description": "A chapel decorated with the bones of some 40,000 people, including a chandelier and a coat of arms. A good day trip together with St. Barbara's Church in Kutná Hora.",
        "transit": "About 1 hour by train from Prague main station to Kutná Hora, then 10 minutes on foot from Kutná Hora hl.n.",
        "hours": "About 09:00–17:00 (shorter in winter)"},
    "national_museum": {"name": "National Museum",
        "description": "The grand building at the top of Wenceslas Square. It played the US Embassy in the film 'Mission: Impossible' (1996). The glass-domed atrium and arched lobby are sights in themselves.",
        "transit": "Right outside Muzeum (metro A/C)",
        "hours": "10:00–18:00"},
    "estates_theatre": {"name": "Estates Theatre",
        "description": "The theatre where Mozart himself conducted the premiere of 'Don Giovanni' in 1787. The opera scenes of the film 'Amadeus' (1984) were shot here.",
        "transit": "3 minutes on foot from Můstek (metro A/B)",
        "hours": "Depends on performances · Visit by seeing a show or joining a guided tour"},
    "cesky_krumlov": {"name": "Český Krumlov",
        "description": "A fairy-tale town wrapped in a bend of the Vltava. It was the setting of the film 'The Illusionist' (2006), and the view of its red roofs from the castle is famous.",
        "transit": "About 3 hours by bus from Na Knížecí or Florenc bus station in Prague",
        "hours": "Town always open · Castle interior tours usually April–October 09:00–17:00 (closed Mondays)"},
    "grandhotel_pupp": {"name": "Grandhotel Pupp (Karlovy Vary)",
        "description": "The landmark hotel of the spa town Karlovy Vary. It appeared as the 'Hotel Splendide' in 'Casino Royale' (2006). The town is also the home of Becherovka and spa wafers.",
        "transit": "About 2 hours 15 minutes by bus from Florenc bus station in Prague",
        "hours": "The lobby and café are open to non-guests"},
    "pravcicka_brana": {"name": "Pravčická brána",
        "description": "Europe's largest natural sandstone arch. A filming location of 'The Chronicles of Narnia: Prince Caspian' (2008), inside Bohemian Switzerland National Park.",
        "transit": "About 1.5 hours by train from Prague to Děčín → bus to Hřensko → about 1 hour's hike",
        "hours": "April–October 10:00–18:00 · Weekends only in winter"},
    "kutna_hora_remarried": {"name": "Kutná Hora old streets (The Remarried Empress)",
        "description": "The medieval silver-mining town where street scenes of the Disney+ drama 'The Remarried Empress' (2026) were filmed. In summer 2025 the crew dressed Šultysova Street and the lanes around it with shops bearing Korean signs. Combine it with St Barbara's Church and the Sedlec Ossuary for a full day trip.",
        "transit": "About 1 hour by train from Prague main station (Praha hl.n.) → at Kutná Hora hl.n. change to the local train to Kutná Hora město (about 10 min) → about 10 min on foot to the centre. Check times in the IDOS or České dráhy app",
        "hours": "The streets are open any time · Shop and café hours vary"},
    "kromeriz_garden": {"name": "Kroměříž Flower Garden (The Remarried Empress)",
        "description": "A 17th-century Baroque garden and UNESCO World Heritage Site. The garden scene where Navier and Heinrey meet in Disney+'s 'The Remarried Empress' was filmed here. Look for the geometric flower beds, the long colonnade lined with statues and the maze.",
        "transit": "About 3 hours by train from Prague main station (change at Přerov or Hulín to the local train to Kroměříž) → about 15–20 min on foot from Kroměříž station. It's far, so we suggest an overnight trip combined with Brno or Olomouc",
        "hours": "Varies by season · Shorter hours or closing days in winter, so check the official information before you go"},
    "petrin": {"name": "Petřín Lookout Tower",
        "description": "A 60 m lookout tower built in 1891 in the style of the Eiffel Tower. It stands at the top of Petřín Hill, with the whole of Prague below you. The mirror maze is right next to it.",
        "transit": "Tram 9, 12, 15, 20, 22 or 23 to Újezd → funicular (public transport tickets valid) → 3 minutes on foot from the top",
        "hours": "About 10:00–20:00 (varies by season)"},
    "st_nicholas_mala": {"name": "St. Nicholas Church (Malá Strana)",
        "description": "A masterpiece of Prague baroque. The gilded interior and the huge ceiling fresco are overwhelming, and classical concerts are held in the evenings.",
        "transit": "Right by Malostranské náměstí (tram 12, 15, 20, 22, 23)",
        "hours": "About 09:00–17:00 (until 16:00 from November to February)"},
    "lennon_wall": {"name": "John Lennon Wall",
        "description": "A wall where people began writing messages of freedom and peace in memory of John Lennon under the communist regime in the 1980s. New paintings and words are still added all the time.",
        "transit": "5 minutes on foot from Hellichova (tram 12, 15, 20, 22, 23)",
        "hours": "24 hours"},
    "riegrovy_sady": {"name": "Riegrovy sady",
        "description": "A park where you can sit on the lawn and watch a sunset panorama that reaches Prague Castle. In the evening locals gather here with a beer to watch the sun go down.",
        "transit": "10 minutes on foot from Jiřího z Poděbrad (metro A)",
        "hours": "24 hours (best around sunset)"},
    "vltava_cruise": {"name": "Evening Vltava River Cruise",
        "description": "A cruise to see the lit-up Prague Castle and Charles Bridge from the river. Some boats include dinner.",
        "transit": "Boarding points differ by company (mostly at Čechův most or Rašínovo nábřeží piers)",
        "hours": "Evening departures (check the company's timetable)"},
    "dancing_house": {"name": "Dancing House",
        "description": "A curving building that looks like a dancing couple, designed by Frank Gehry and Vlado Milunić and completed in 1996. The rooftop bar has a view of the riverside.",
        "transit": "Right by Jiráskovo náměstí (tram 5, 17)",
        "hours": "Outside always visible · Check the rooftop bar's opening hours"},
    "letna": {"name": "Letná Park & Metronome",
        "description": "A park on the hill north of the Vltava. The view from the giant metronome, with the river and its bridges lined up one after another, is famous, and there is a beer garden too.",
        "transit": "10 minutes up the steps from Čechův most (tram 17)",
        "hours": "24 hours"},
    "wenceslas_square": {"name": "Wenceslas Square",
        "description": "The long square and boulevard that was the stage of the 1989 Velvet Revolution. The National Museum and the statue of St. Wenceslas stand at the top.",
        "transit": "Můstek (metro A/B) or Muzeum (metro A/C)",
        "hours": "24 hours"},
    "municipal_house": {"name": "Municipal House",
        "description": "Czech Art Nouveau at its best, with rooms decorated by Alfons Mucha and Smetana Hall. The ground-floor café and restaurant are beautiful too. It stands right next to the Powder Tower.",
        "transit": "Right by Náměstí Republiky (metro B)",
        "hours": "Building about 10:00–20:00 · Interior rooms by guided tour"},
    "na_prikope": {"name": "Na Příkopě",
        "description": "Prague's main shopping street, linking Wenceslas Square and Republic Square. Big-brand stores, shopping arcades and the Moser crystal store are here.",
        "transit": "Můstek (metro A/B) or Náměstí Republiky (metro B)",
        "hours": "Most shops 10:00–20:00"},
    "palladium": {"name": "Palladium Shopping Centre",
        "description": "A large central mall in former army barracks. With some 200 shops and a supermarket (Albert) in the basement, it is easy to buy souvenirs and food in one go.",
        "transit": "Directly connected to Náměstí Republiky (metro B)",
        "hours": "About 09:00–21:00 (until 22:00 Thursday–Saturday)"},
    "celetna": {"name": "Celetná Street & Powder Tower",
        "description": "The old Royal Route from the Powder Tower to Old Town Square, lined with crystal, marionette and souvenir shops.",
        "transit": "3 minutes on foot from Náměstí Republiky (metro B)",
        "hours": "Shops usually 10:00–20:00 · Powder Tower viewpoint about 10:00–18:00"},
    "havel_market": {"name": "Havel's Market",
        "description": "An open-air market in the Old Town since the 13th century, with stalls selling fruit, crafts, marionettes and souvenirs.",
        "transit": "3 minutes on foot from Můstek (metro A/B)",
        "hours": "About 07:00–19:00"},
    "parizska": {"name": "Pařížská Street",
        "description": "Prague's luxury shopping street running through the Jewish Quarter, with high-end brand stores between Art Nouveau buildings.",
        "transit": "5 minutes on foot from Staroměstská (metro A)",
        "hours": "Most shops 10:00–19:00"},
    "naplavka": {"name": "Náplavka Saturday Farmers' Market",
        "description": "A farmers' market on the Vltava embankment every Saturday morning. Taste Czech cheese, bread, sausages and craft beer while strolling along the river.",
        "transit": "3 minutes on foot from Výtoň (tram 2, 3, 7, 17)",
        "hours": "Saturdays 08:00–14:00"},
}

PRODUCT_CATEGORIES = {
    "crystal": {"name": "Bohemian Crystal & Glass", "intro": "Bohemia has been famous for glassmaking for centuries. The No. 1 souvenir from the Czech Republic."},
    "garnet": {"name": "Czech Garnet Jewellery", "intro": "Jewellery made with the small, deep-red garnets (Bohemian garnets) found in northern Bohemia."},
    "marionette": {"name": "Marionettes & Wooden Toys", "intro": "The Czech Republic is a land of puppet theatre, with plenty of hand-carved wooden puppets and toys."},
    "cosmetics": {"name": "Natural Cosmetics", "intro": "Cosmetics made with very Czech ingredients such as beer, wine, spa water and herbs."},
    "drinks": {"name": "Drinks", "intro": "Czechs drink the most beer per person in the world, and there are many unusual drinks besides beer."},
    "snacks": {"name": "Snacks", "intro": "Czech treats that are easy to share."},
    "design": {"name": "Czech Design Pieces", "intro": "Pieces in the Cubist style that flourished only in the Czech lands in the early 20th century."},
}

PRODUCTS = {
    "crystal_glass": {"name": "Crystal Glasses & Vases",
        "description": "Clear, weighty Bohemian crystal. Wine glasses, decanters and vases are popular.",
        "tip": "It breaks easily, so ask the shop to wrap it well (bubble wrap) and carry it on the plane."},
    "garnet_jewelry": {"name": "Garnet Rings, Earrings & Necklaces",
        "description": "Deep-red stones loved by 19th-century European aristocracy. Traditional designs set with many small stones close together.",
        "tip": "Tourist spots also sell glass imitations. Buy where you get a certificate of origin (Certifikát)."},
    "marionette": {"name": "Marionettes",
        "description": "Wooden puppets worked by strings. Traditional characters like witches, knights and jesters are common.",
        "tip": "Cheap factory-made puppets and workshop handmade ones differ a lot in price and quality. Look at the carved faces and the joints."},
    "wooden_toys": {"name": "Wooden Toys",
        "description": "Wooden blocks, spinning tops and dolls made the traditional Czech way. Great gifts for children."},
    "beer_cosmetics": {"name": "Beer & Spa Cosmetics",
        "description": "Beer-yeast shampoo, wine hand cream, Karlovy Vary spa salt and more. Light and small, so popular as gifts.",
        "tip": "Check the 100 ml cabin limit for liquids."},
    "herbal_cosmetics": {"name": "Herbal Soaps & Oils",
        "description": "Soaps and oils made with lavender, rose and other herbs grown on Czech farms."},
    "becherovka": {"name": "Becherovka",
        "description": "A herbal liqueur from Karlovy Vary, the Czechs' 'national drink' that they sip like a digestive.",
        "tip": "Supermarkets in town are usually cheaper than the airport duty-free."},
    "czech_beer": {"name": "Czech Beer",
        "description": "From famous names like Pilsner Urquell, Kozel and Budvar to small-brewery beers.",
        "tip": "Wrap bottles in clothes so they don't break and put them in checked baggage."},
    "absinthe": {"name": "Absinthe",
        "description": "A strong green herbal spirit. The Czech Republic was one of the few countries where absinthe was freely sold.",
        "tip": "At around 70% alcohol, check airline rules for checked baggage (70% alcohol or less)."},
    "spa_wafers": {"name": "Spa Wafers",
        "description": "Round, thin wafers from the spa town of Karlovy Vary, in vanilla, chocolate and hazelnut flavours.",
        "tip": "They break easily, so pack them at the top of your suitcase."},
    "cubist_design": {"name": "Cubist Ceramics & Glass",
        "description": "Teacups, vases and plates with angular geometric patterns. Official reproductions of Czech Cubist designers' work."},
}

SHOPS = {
    "moser": {"area": "Old Town · Na Příkopě", "note": "The store of the leading Czech crystal brand, since 1857. Prices are high, but you get a certificate of quality."},
    "erpet": {"area": "Old Town Square", "note": "A large crystal and garnet store on Old Town Square, with a wide range to compare in one place."},
    "granat": {"area": "Old Town · Dlouhá Street", "note": "The own store of the cooperative that mines and cuts Czech garnets. You can get a certificate of origin."},
    "truhlar": {"area": "Malá Strana · by Charles Bridge", "note": "A shop for wooden marionettes made in its own workshop, close to the Malá Strana end of Charles Bridge."},
    "manufaktura": {"area": "Old Town · Melantrichova Street", "note": "A Czech brand selling natural cosmetics (beer, wine and spa ingredients), wooden toys and crafts."},
    "botanicus": {"area": "Old Town · Ungelt courtyard", "note": "Soaps, oils and cosmetics made from herbs grown on a Czech farm, in the Ungelt courtyard behind the Týn Church."},
    "absintherie": {"area": "Old Town · Jilská Street", "note": "A bar and shop where you can taste and buy Czech absinthe."},
    "pivni_galerie": {"area": "Holešovice", "note": "A beer shop with hundreds of bottled beers from small Czech breweries, a little outside the centre."},
    "albert_palladium": {"name": "Albert supermarket (Palladium)", "area": "Republic Square · Palladium mall",
        "note": "A large supermarket in the basement of the Palladium mall, handy for food souvenirs like Becherovka, beer and spa wafers."},
    "kubista": {"area": "Old Town · House of the Black Madonna", "note": "A design shop on the ground floor of the Cubist 'House of the Black Madonna', selling reproductions of Cubist ceramics, glass and furniture."},
}

# Family's places in 장소공유, keyed by their Korean name (their DB ids differ between installs)
PLACES_BY_NAME = {
    "구시가지 광장": {"name": "Old Town Square",
        "description": "Where we took our first walk at sunset on the day we arrived. St. Nicholas Church, the Týn Church and the Astronomical Clock with its hourly puppet show are all here. Go early in the morning, when there are fewer tourists, to see the clock in peace. (Journal Day 1–2)"},
    "공화국 광장": {"name": "Republic Square",
        "description": "A square with trams passing through, a nice spot for a drink on a terrace at sunset. We also did some evening shopping in the streets around it. (Journal Day 3)"},
    "프라하 성": {"name": "Prague Castle",
        "description": "Over two days we saw the stained glass of St. Vitus Cathedral, the little houses of Golden Lane and the Royal Garden. The sunset view from the walls is especially good. (Journal Day 4–5)"},
    "스트라호프 수도원": {"name": "Strahov Monastery",
        "description": "A monastery church with striking dark wood, gilded decoration and ceiling frescoes. It sits on the hill on the way to Prague Castle, so the two go well together. (Journal Day 4)"},
    "까를교": {"name": "Charles Bridge",
        "description": "The bridge you cross through the Old Town Bridge Tower, looking towards Prague Castle. Lovely by day, but especially beautiful at sunset and at night when it is lit up. (Journal Day 3–5)"},
    "블타바 강변": {"name": "Vltava Riverside",
        "description": "A riverside path near Charles Bridge where you can watch coypus and ducks. At night an evening cruise shows the lit-up Prague Castle and Charles Bridge from the river. (Journal Day 3–6)"},
    "말라스트라나": {"name": "Malá Strana",
        "description": "The neighbourhood of St. Nicholas Church with its gilded interior and the John Lennon Wall. The night we came back from Dresden we had shabu-shabu for dinner and saw the church lit up. (Journal Day 4, 6)"},
    "드레스덴 (독일)": {"name": "Dresden (Germany)",
        "description": "A German city we visited on a day trip from Prague. You can see the Frauenkirche, the Zwinger and walk along the Elbe in one day. (Journal Day 6)"},
    "체스키 크룸로프": {"name": "Český Krumlov",
        "description": "A fairy-tale town along the winding Vltava. The view of the old town from the castle and an evening walk at sunset stay with us. (Journal Day 7–8)"},
    "흘루보카 성": {"name": "Hluboká Castle",
        "description": "The 'swan castle' with beautiful white neo-Gothic walls. Highlights are the hunting-trophy rooms, the stained-glass stair windows and the gardens. It is in South Bohemia between Prague and Český Krumlov, an easy stop on the way. (Journal Day 8)"},
    "비노흐라디": {"name": "Vinohrady",
        "description": "The quiet residential area where we stayed at the end of the trip. Tree-shaded streets with many cafés and restaurants, perfect for relaxed mornings and meals. (Journal Day 8–10)"},
    "국립 박물관": {"name": "National Museum",
        "description": "The museum at the top of Wenceslas Square. The glass-domed atrium, arched lobby and dome ceiling paintings make the building itself a sight. (Journal Day 9)"},
    "리흐로비 공원 (Riegrovy sady)": {"name": "Riegrovy sady",
        "description": "A park where you can sit on the lawn and enjoy a sunset panorama all the way to Prague Castle. People gather here in the evening to watch the sun go down. (Journal Day 9)"},
    "바츨라프 하벨 공항": {"name": "Václav Havel Airport",
        "description": "Prague's international airport. To the centre, bus 119 plus metro line A is cheap and quick. (Journal Day 10)"},
}



# English shipping info for products (merged into PRODUCTS above)
PRODUCT_SHIPPING = {
    "crystal_glass": {
        "ship_method": "First ask the crystal shop whether it ships abroad after you buy. If you send it yourself, international express (DHL, UPS) is the safest. Double 'fragile' packing and insurance are recommended.",
        "ship_cost": "About ₩100,000–153,000 (1,650–2,540 Kč) for a 2–5 kg box of glasses or vases (express; insurance and packing extra)"},
    "garnet_jewelry": {
        "ship_method": "Small and light, so carrying it home yourself is cheapest. If you send it, declare its value and use insured international express or registered Czech Post parcel.",
        "ship_cost": "About ₩100,000 (1,650 Kč) for a small box up to 2 kg (express)"},
    "marionette": {
        "ship_method": "Large puppets are charged by box size (volumetric weight), not actual weight. Ask the workshop for a sturdy box and send it by international express.",
        "ship_cost": "Around ₩153,000 (2,540 Kč) for a medium puppet box; ₩234,000 (3,880 Kč) or more for large ones (express 5–10 kg rates)"},
    "wooden_toys": {
        "ship_method": "Light and hard to break, so a Czech Post (Česká pošta) international parcel works fine. Use international express if you want it fast.",
        "ship_cost": "About ₩100,000 (1,650 Kč) for 2 kg by express · Czech Post parcels are usually cheaper (check at the counter)"},
    "beer_cosmetics": {
        "ship_method": "Many carriers restrict liquids and sprays. Send creams and solid soaps, and pack liquids in your checked luggage.",
        "ship_cost": "About ₩100,000 (1,650 Kč) for 2 kg (express)"},
    "herbal_cosmetics": {
        "ship_method": "Solid soaps are easy to send, but carriers may restrict liquids such as oils. Ask the carrier before sending.",
        "ship_cost": "About ₩100,000 (1,650 Kč) for 2 kg (express)"},
    "becherovka": {
        "ship_method": "Most postal and express services don't accept alcohol from private senders. Bring it in your checked luggage. Entering Korea, 2 bottles of alcohol (2 L and US$400 in total) are duty-free.",
        "ship_cost": "Checked luggage instead of shipping (no extra cost within your baggage allowance)"},
    "czech_beer": {
        "ship_method": "Private international shipping of beer is rarely accepted either. Wrap it in clothes and bring it in checked luggage. Korea's duty-free limit is 2 bottles of alcohol (2 L and US$400 in total).",
        "ship_cost": "Checked luggage instead of shipping"},
    "absinthe": {
        "ship_method": "As alcohol it's hard to ship, and spirits over 70% ABV aren't allowed even in checked luggage. Check the strength on the bottle.",
        "ship_cost": "Checked luggage instead of shipping (70% ABV or less only)"},
    "spa_wafers": {
        "ship_method": "You can send them, but shipping costs far more than the wafers. Better to pack them at the top of your suitcase.",
        "ship_cost": "About ₩100,000 (1,650 Kč) for 2 kg by express (several times the price of the wafers)"},
    "cubist_design": {
        "ship_method": "Ceramics and glass need 'fragile' packing. Ask the shop if it ships abroad; if not, use international express.",
        "ship_cost": "About ₩100,000–153,000 (1,650–2,540 Kč) for a 2–5 kg box (express; insurance and packing extra)"},
}
_WEIGHT_EN = {"garnet_jewelry": "up to 2 kg", "marionette": "5–10 kg (volumetric)", "wooden_toys": "about 2 kg",
              "beer_cosmetics": "about 2 kg", "herbal_cosmetics": "about 2 kg", "spa_wafers": "about 2 kg"}
for _pid, _w in _WEIGHT_EN.items():
    PRODUCT_SHIPPING[_pid]["ship_weight"] = _w
for _pid, _fields in PRODUCT_SHIPPING.items():
    PRODUCTS.setdefault(_pid, {}).update(_fields)


def seed_english():
    """Store bundled English texts that are missing (startup). Returns how many were added."""
    n = seed_texts("attraction", "en", ATTRACTIONS)
    n += seed_texts("product_category", "en", PRODUCT_CATEGORIES)
    n += seed_texts("product", "en", PRODUCTS)
    n += seed_texts("shop", "en", SHOPS)
    conn = dbmod.get_conn()
    try:
        from .seed_places import FAMILY_EMAIL
        rows = conn.execute("""SELECT places.id, places.name FROM places JOIN users ON users.id = places.user_id
                               WHERE users.email = ?""", (FAMILY_EMAIL,)).fetchall()
    finally:
        conn.close()
    n += seed_texts("place", "en", {r["id"]: PLACES_BY_NAME[r["name"]] for r in rows if r["name"] in PLACES_BY_NAME})
    if n:
        print(f"[i18n] added {n} English texts", flush=True)
    return n

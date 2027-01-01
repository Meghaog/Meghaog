import json, os, random, urllib.request

def fetch():
    query = """query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{
      weeks{contributionDays{weekday contributionLevel}}}}}}"""
    body = json.dumps({"query": query, "variables": {"u": os.environ["GH_USER"]}}).encode()
    req = urllib.request.Request("https://api.github.com/graphql", body,
          {"Authorization": "bearer " + os.environ["GH_TOKEN"]})
    data = json.load(urllib.request.urlopen(req))
    return data["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]

def build(weeks):
    levels = {"FIRST_QUARTILE": "#22d3ee", "SECOND_QUARTILE": "#a855f7",
              "THIRD_QUARTILE": "#f97316", "FOURTH_QUARTILE": "#facc15"}
    cells, empty = {}, []
    for x, week in enumerate(weeks):
        for day in week["contributionDays"]:
            pos = (x, day["weekday"])
            if day["contributionLevel"] in levels:
                cells[pos] = levels[day["contributionLevel"]]
            else:
                empty.append(pos)

    # group neighbouring commit days into pieces of up to 4 blocks, bottom first
    random.seed(7)
    left, pieces = set(cells), []
    while left:
        piece = [max(left, key=lambda p: (p[1], -p[0]))]
        left.remove(piece[0])
        while len(piece) < 4:
            near = sorted({(x+dx, y+dy) for x, y in piece
                           for dx, dy in ((1,0),(-1,0),(0,1),(0,-1))} & left)
            if not near:
                break
            nxt = random.choice(near)
            piece.append(nxt)
            left.remove(nxt)
        pieces.append(piece)

    def rect(p, color):
        return f'<rect x="{p[0]*15+10}" y="{p[1]*15+40}" width="12" height="12" rx="2" fill="{color}"/>'

    width = len(weeks)*15 + 17
    css, body = [], [rect(p, "#21262d") for p in empty + list(cells)]
    for i, piece in enumerate(pieces):
        start = i * 70 / len(pieces)
        css.append(f"@keyframes p{i}{{0%,{start:.2f}%{{transform:translateY(-150px);opacity:0}}"
                   f"{start+.1:.2f}%{{opacity:1}}{start+6:.2f}%,90%{{transform:translateY(0);opacity:1}}"
                   f"95%,100%{{opacity:0}}}}.p{i}{{opacity:0;animation:p{i} 20s linear infinite}}")
        color = cells[piece[0]]
        body.append(f'<g class="p{i}">' + "".join(rect(p, color) for p in piece) + "</g>")

    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="155" viewBox="0 0 {width} 155">'
            f'<style>{"".join(css)}</style><rect width="{width}" height="155" rx="8" fill="#0d1117"/>'
            f'<text x="10" y="24" fill="#e6edf3" font-family="monospace" font-size="13">COMMIT TETRIS</text>'
            + "".join(body) + "</svg>")

if __name__ == "__main__":
    with open("tetris.svg", "w") as f:
        f.write(build(fetch()))

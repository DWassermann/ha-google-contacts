"""Common short forms of first names, for comparing contacts."""

from __future__ import annotations

# Each line is one name. A form can belong to several names.
_NAMES = """
alexander alex sascha sasha xander
alexandra alex alexa sandra sascha
andreas andi andy andre andrew
andrea andi
angelika geli angie angela
anna anni anne annette anja ann annie
anton toni tony anthony antonio
antonia toni
barbara babsi bärbel barb barbie
benedikt bene benedict
benjamin ben benni benny
bernhard bernd berni
birgit biggi gitti brigitte
carolin caroline carolina karolin karoline caro karo lina
charlotte lotte charlie lotti
christian chris christoph
christina christine kristina kristin tina chrissi chris christa
christopher christoph chris stoffel
claudia claudi
cornelia conny nele
corinna corina
daniel dani danny dan
daniela dani danny
david dave
dominik domi nik dominic
dorothea doris thea dorothee
elisabeth elizabeth lisa lisbeth elli sissi beth liz lisi betty elisa
emanuel manuel manu emmanuel
eva evi
fabian fabi
felicitas feli
ferdinand ferdi
florian flo
franz franzi frank francis
franziska franzi sissi francesca
friedrich fritz friedl frederick fred
gabriele gabi gaby gabriela
georg schorsch george jörg jürgen
gerhard gerd gert
gertrud traudl trudi
günther günter gunter
hannelore hanne
hans johann johannes hannes john jonny jo
heinrich heiner heinz heini henry
helene leni lena elena helen
herbert herbie
hildegard hilde
ingeborg inge
isabella isabell isabel isabelle isa bella
jakob jacob jake jakl
jennifer jenny jenni
jessica jessi jess jessy
joachim achim jochen jo
johanna hanna hannah jo
jonas joni
jonathan john jon joni
josef joseph sepp jupp beppo joe seppi
josefine josephine josefa josi finni
julia jule juli
julian juli jul
karl carl charles charly
katharina kathi kati kathrin katrin katja käthe catherine kate katie kathy katarina
klaus claus nikolaus nico niko nicholas nick
konrad conny
kornelia conny nele
leonhard leo hartl lenny leonard
leonie leo
lorenz lenz laurenz
ludwig lutz lui wiggerl louis
lukas luke luca luki lucas
magdalena lena leni magda madeleine
manfred manni mane fred
manuela manu ela
marcel marci
margarete gretel grete margit rita greta margarethe margaret maggie peggy gretl
maria mia marie mary mitzi ria
marianne nanni
markus marc mark marcus max
martin mart
martina tina
matthias matze hias matt mathias
matthäus matze matthew matt
maximilian max maxi maximilien
maximiliane maxi
melanie mel meli melli
michael michi mike micha mich mick
michaela michi ela michelle
monika moni monica
nadine nadi
natalie nati nathalie natalia
nicole nicki niki nici nicola nico
nikolas nico niko nick nicholas niklas nicolas
oliver oli olli
patricia patrizia pat patty trish
patrick pat paddy
peter pete petr
philipp phil philip lipp
philomena mena philo
rainer reiner
rebecca becky rebekka becci
regina gina regine
reinhold
richard richie rick dick richi
robert rob robbie bob bert
roland roli
rudolf rudi
sabine bine sabi
sabrina brina
samuel sam sammy
sandra sandy
sebastian basti bastian wastl seb
siegfried sigi
sigrid sigi
silvia sylvia silvi sylvi
simon simi
simone simi
sofia sofie sophia sophie
stefan stephan steffen steve steven stephen
stefanie stephanie steffi steffie stephi stefani steff steffy fanny
susanne susi sanne susan susanna sue suzanne
tamara tami
theodor theo ted
theresa therese resi teresa tessa
thomas tom tommy thom
tobias tobi toby
ulrich uli ulli
ulrike uli ulli rike ulla
ursula uschi ulla
valentin vale valentino
valerie vali
vanessa nessi
verena vreni vere
veronika vroni veronica vero ronja vronika
viktoria vicky vicki victoria viki tori
vinzenz vinz vincent
walter walt walther
waltraud traudl
werner
wilhelm willi willy william bill will
wolfgang wolfi wolf
xaver xavi
yvonne ivonne
zacharias zach
"""


def _fold(text: str) -> str:
    return text.translate(str.maketrans({"ä": "ae", "ö": "oe", "ü": "ue"}))


_FORMS: dict[str, set[int]] = {}
for _number, _line in enumerate(_NAMES.strip().splitlines()):
    for _form in _line.split():
        _FORMS.setdefault(_fold(_form), set()).add(_number)


def same_first_name(one: frozenset[str], two: frozenset[str]) -> bool:
    """Return whether two first names, as words, can be forms of the same name."""
    names = [set().union(*(_FORMS.get(w, ()) for w in words)) for words in (one, two)]
    return bool(names[0] & names[1])

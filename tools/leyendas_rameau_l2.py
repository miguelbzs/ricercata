"""Leyendas (en/es) de los ejemplos musicales del libro II de Rameau (figs. 23–99).

Uso: python3 tools/leyendas_rameau_l2.py rameau-traite-1722
Añade o sustituye las entradas 23–98 de figuras/leyendas.json.
"""
import json, sys

B = sys.argv[1]
P = f"{B}/figuras/leyendas.json"
L = json.load(open(P))

STD_EN = " Shown as printed (diamond heads, centred stems, old clefs) and in a modern transcription."
STD_ES = " Se muestra como en el impreso (cabezas en rombo, plicas centradas, claves antiguas) y en transcripción moderna."
APPROX_EN = (" The pitches and rhythms of the quick passages are an approximate reading of a small, worn engraving: "
             "the facsimile on the right is authoritative.")
APPROX_ES = (" Las alturas y los ritmos de los pasajes rápidos son una lectura aproximada de un grabado pequeño y gastado: "
             "manda el facsímil de la derecha.")
UNIT_EN = (" Rameau’s proposed notation: the note placed before the clef gives the value of one beat, the figure the number of beats; "
           "the modern transcription replaces both with an ordinary time signature.")
UNIT_ES = (" Notación que propone Rameau: la nota puesta antes de la clave da el valor de un tiempo y la cifra el número de tiempos; "
           "la transcripción moderna los sustituye por una indicación de compás corriente.")

D = {
 23: ("Perfect cadence in the major and in the minor mode, each part labelled with its role (octave, seventh or minor dissonance, leading note or major dissonance, fifth, dominant); fundamental bass below.",
      "Cadencia perfecta en el modo mayor y en el menor, con el papel de cada parte (octava, séptima o disonancia menor, nota sensible o disonancia mayor, quinta, dominante); bajo fundamental debajo."),
 24: ("Zarlino’s example (Terza parte, cap. 61) with the fundamental bass Rameau adds; the clefs of the upper parts are deduced from the tritone at A and the false fifth at B that the text describes.",
      "Ejemplo de Zarlino (Terza parte, cap. 61) con el bajo fundamental que añade Rameau; las claves de las partes superiores se deducen del tritono en A y la quinta falsa en B que describe el texto."),
 25: ("Zarlino’s two-part example (parte acuta, parte grave) completed with the added parts and the added fundamental bass.",
      "El ejemplo a dos partes de Zarlino (parte acuta, parte grave) completado con las partes añadidas y el bajo fundamental añadido."),
 26: ("The same example of Zarlino, read as an irregular cadence, with its fundamental bass.",
      "El mismo ejemplo de Zarlino, leído como cadencia irregular, con su bajo fundamental."),
 27: ("Interrupted cadence (cadence rompuë) in the major and in the minor mode.",
      "Cadencia rota (cadence rompuë) en el modo mayor y en el menor."),
 28: ("Irregular cadence in the major and in the minor mode; the curved brackets of the engraving that join two parts (dissonance of the second, of the seventh) are left out. Laid out as in the reformed Chapter VII of the Supplément, which replaces the chapter of 1722.",
      "Cadencia irregular en el modo mayor y en el menor; se omiten las llaves del grabado que unen dos partes (disonancia de segunda, de séptima). Dispuesta como en el capítulo VII reformado del Suplemento, que sustituye al capítulo de 1722."),
 29: ("Masson’s example of the inverted irregular cadence, with the fundamental bass Rameau adds (as in the reformed Chapter VII of the Supplément).",
      "Ejemplo de Masson de la cadencia irregular invertida, con el bajo fundamental que añade Rameau (como en el capítulo VII reformado del Suplemento)."),
 30: ("Perfect and irregular cadences with the consonances in the first treble and the dissonances in the second: B marks the prepared dissonances, F the unprepared ones; the lines in the engraving show how each dissonance moves. From the reformed Chapter VII of the Supplément.",
      "Cadencias perfectas e irregulares con las consonancias en el primer tiple y las disonancias en el segundo: B marca las disonancias preparadas y F las no preparadas; las líneas del grabado indican cómo se mueve cada disonancia. Del capítulo VII reformado del Suplemento."),
 31: ("A chain of sevenths (A, B, C) between two tonics, with its fundamental bass.",
      "Una cadena de séptimas (A, B, C) entre dos tónicas, con su bajo fundamental."),
 32: ("‘Example of the whole’: four upper parts, each figured so that it can serve as a bass, a figured basso continuo and the fundamental bass, with the letters that the text refers to.",
      "«Ejemplo del todo»: cuatro partes superiores, cada una cifrada para poder servir de bajo, un bajo continuo cifrado y el bajo fundamental, con las letras a las que remite el texto."),
 33: ("Chords by supposition: the tenor represents the fundamental bass, the bass of the chords by supposition lies below it.",
      "Acordes por suposición: la taille representa el bajo fundamental y el bajo de los acordes por suposición queda por debajo."),
 34: ("The chord of the eleventh by supposition, in triple time.", "El acorde de oncena por suposición, en compás ternario."),
 35: ("Perfect cadence in the minor mode, and the same cadence avoided by borrowing; the lowest staves give the basses by supposition.",
      "Cadencia perfecta en el modo menor, y la misma cadencia evitada por préstamo; los pentagramas inferiores dan los bajos por suposición."),
 36: ("Zarlino’s example (Terza parte, cap. 30): a false fifth over the syncopated bass.", "Ejemplo de Zarlino (Terza parte, cap. 30): una quinta falsa sobre el bajo sincopado."),
 37: ("The notes marked C belong to one and the same chord.", "Las notas marcadas con C pertenecen a un mismo acorde."),
 38: ("Successions of perfect and false fifths, like the one Zarlino gives between Canto and Tenore (Terza parte, cap. 61).",
      "Sucesiones de quintas justas y falsas, como la que da Zarlino entre Canto y Tenore (Terza parte, cap. 61)."),
 39: ("The examples of the seventh and of the fifth brought together.", "Los ejemplos de la séptima y de la quinta reunidos."),
 40: ("Masson’s basses, a bass whose final is natural, and the fundamental bass.", "Los bajos de Masson, un bajo cuya final es natural, y el bajo fundamental."),
 41: ("A and B: minor dissonances prepared; C: a major dissonance, which cannot be prepared.", "A y B: disonancias menores preparadas; C: una disonancia mayor, que no puede prepararse."),
 42: ("The seventh not prepared, at J and L. The custodes (guidons) of the engraving are left out.", "La séptima sin preparar, en J y L. Se omiten los guiones (guidons) del grabado."),
 43: ("The motion of the thirds and sixths: major third rising to the octave, major sixth rising to the octave, minor third falling to the sixth, minor sixth falling to the fifth (the captions are those of the engraving, under each pair).",
      "El movimiento de las terceras y sextas: tercera mayor que sube a la octava, sexta mayor que sube a la octava, tercera menor que baja a la sexta, sexta menor que baja a la quinta (los rótulos del grabado van debajo de cada par)."),
 44: ("Two custodes (guidons), the signs that show where a part goes next: one rising, one falling.", "Dos guiones (guidons), los signos que indican adónde va después una parte: uno sube y otro baja."),
 45: ("Perfect cadence, perfect cadence inverted, avoided cadence and its inversion (captions under each pair in the engraving).",
      "Cadencia perfecta, cadencia perfecta invertida, cadencia evitada y su inversión (los rótulos van debajo de cada par en el grabado)."),
 46: ("Irregular cadence avoided by the seventh added to the second degree, and its inversion.", "Cadencia irregular evitada por la séptima añadida al segundo grado, y su inversión."),
 47: ("Irregular cadence with the added sixth.", "Cadencia irregular con la sexta añadida."),
 48: ("The minor sixth rising to the octave.", "La sexta menor que sube a la octava."),
 49: ("Fundamental bass of an irregular cadence (A–B) and of a perfect one (B–C).", "Bajo fundamental de una cadencia irregular (A–B) y de una perfecta (B–C)."),
 50: ("The minor third rising to the octave.", "La tercera menor que sube a la octava."),
 51: ("Fundamental bass of a perfect cadence.", "Bajo fundamental de una cadencia perfecta."),
 52: ("The minor third rising to the octave, in the key of A or D.", "La tercera menor que sube a la octava, en el tono de la o de re."),
 53: ("A: the minor third falls as it should; B: so does the minor sixth.", "A: la tercera menor baja como debe; B: también la sexta menor."),
 54: ("A is good; B is not, because the leading note is doubled at C and rises to D.", "A es bueno; B no, porque la nota sensible está doblada en C y sube a D."),
 55: ("The chord of the seventh and its inversions over one fundamental sound; the names of the lowest notes (La, Ut, Mi) appear in the engraving beside each chord.",
      "El acorde de séptima y sus inversiones sobre un mismo sonido fundamental; los nombres de las notas graves (La, Ut, Mi) aparecen en el grabado junto a cada acorde."),
 56: ("The second and the fourth in syncopation (A–E).", "La segunda y la cuarta en síncopa (A–E)."),
 57: ("‘These chords serve for every bass’: the same chords over the basses of the inverted chords, the fundamental bass and the basses of the chords by supposition.",
      "«Estos acordes sirven para cada bajo»: los mismos acordes sobre los bajos de los acordes invertidos, el bajo fundamental y los bajos de los acordes por suposición."),
 58: ("A syncopated bass and its fundamental bass.", "Un bajo sincopado y su bajo fundamental."),
 59: ("Masson’s example (Traité, p. 77): the bass syncopates under the seventh.", "Ejemplo de Masson (Traité, p. 77): el bajo hace síncopa bajo la séptima."),
 60: ("Zarlino’s example (Terza parte, cap. 30, fol. 210).", "Ejemplo de Zarlino (Terza parte, cap. 30, fol. 210)."),
 61: ("Interrupted cadences in a chain of sixths, with the fundamental bass.", "Cadencias rotas en una cadena de sextas, con el bajo fundamental."),
 62: ("The seventh resolved by another seventh: added part, upper parts, basso continuo and fundamental bass, with the letters of the text.",
      "La séptima resuelta por otra séptima: parte añadida, partes superiores, bajo continuo y bajo fundamental, con las letras del texto."),
 63: ("The ninth resolved by the third (a small example within the line of text).", "La novena resuelta por la tercera (pequeño ejemplo dentro de la línea de texto)."),
 64: ("Fundamental bass of two avoided perfect cadences.", "Bajo fundamental de dos cadencias perfectas evitadas."),
 65: ("The custos (guidon).", "El guion (guidon)."),
 66: ("Inverted bass and fundamental bass.", "Bajo invertido y bajo fundamental."),
 67: ("Two crossing parts with passing quavers.", "Dos partes que se cruzan, con corcheas de paso."),
 68: ("The fourth over the bass.", "La cuarta sobre el bajo."),
 69: ("The seventh resolved as the bass falls a fifth.", "La séptima resuelta cuando el bajo baja una quinta."),
 70: ("The same, in four parts.", "Lo mismo, a cuatro partes."),
 71: ("The same, in three parts; the first chord has no bass note in the engraving.", "Lo mismo, a tres partes; el primer acorde no tiene nota en el bajo en el grabado."),
 72: ("Sixth and seventh; the alternatives marked ‘ou’ in the engraving are left out of the transcription.", "Sexta y séptima; las variantes marcadas «ou» en el grabado se omiten en la transcripción."),
 73: ("The pedal point (son permanent, point d’orgue); the alternatives marked ‘ou’ are left out.", "El pedal (son permanent, point d’orgue); se omiten las variantes marcadas «ou»."),
 74: ("M. de Brossard’s example (p. 131, ninth bar), with the fundamental bass added.", "Ejemplo de M. de Brossard (p. 131, novena medida), con el bajo fundamental añadido."),
 75: ("Another example, with basso continuo (B. C.) and fundamental bass (B. F.).", "Otro ejemplo, con bajo continuo (B. C.) y bajo fundamental (B. F.)."),
 76: ("Minor and major dissonance; the C clefs are read from the position of the clef box and the reading is doubtful.", "Disonancia menor y mayor; las claves de do se leen por la posición de la caja de la clave y la lectura es dudosa."),
 77: ("Zarlino’s example (Quarta parte, cap. 13): principal and collateral mode on Ut, with the letters d, b, a of the text.", "Ejemplo de Zarlino (Quarta parte, cap. 13): modo principal y colateral sobre Ut, con las letras d, b, a del texto."),
 78: ("Bars of four beats: very slow, slow, rather quick or gay, quick.", "Compases de cuatro tiempos: muy lento, lento, un poco vivo o alegre, vivo."),
 79: ("Bars of two beats: slow, gaily, quick, very quick.", "Compases de dos tiempos: lento, alegre, vivo, muy vivo."),
 80: ("Bars of three beats: very slow, slow, gaily, quick, very quick.", "Compases de tres tiempos: muy lento, lento, alegre, vivo, muy vivo."),
 81: ("Three beats, each worth three equal notes (a dotted note before the clef).", "Tres tiempos, cada uno de tres notas iguales (una nota con puntillo antes de la clave)."),
 82: ("Two beats, each worth three equal notes.", "Dos tiempos, cada uno de tres notas iguales."),
 83: ("Four beats, each worth three equal notes.", "Cuatro tiempos, cada uno de tres notas iguales."),
 84: ("Two unequal beats: the two notes before the clef show that the first beat is worth twice the second.", "Dos tiempos desiguales: las dos notas antes de la clave indican que el primer tiempo vale el doble del segundo."),
 85: ("Four unequal beats.", "Cuatro tiempos desiguales."),
 86: ("Six unequal beats.", "Seis tiempos desiguales."),
 87: ("The sharp or the flat set by the note before the clef shows whether the key is major or minor.", "El sostenido o el bemol junto a la nota antes de la clave indican si el tono es mayor o menor."),
 88: ("The movement of the allemande and of the courante.", "El movimiento de la alemanda y de la corrente."),
 89: ("The movement of the sarabande, as Rameau would mark it and as custom marks it.", "El movimiento de la zarabanda, como la marcaría Rameau y como la marca la costumbre."),
 90: ("The movement of the minuet, and as custom marks it.", "El movimiento del minué, y como lo marca la costumbre."),
 91: ("The movement of the passepied and of the canaries.", "El movimiento del passepied y del canario."),
 92: ("The movement of the French and of the Italian gigue, with two further ways (‘ou’) of marking it.", "El movimiento de la giga francesa y de la italiana, con otras dos maneras («ou») de marcarlo."),
 93: ("The movement of the loure and of the gavotte.", "El movimiento de la loure y de la gavota."),
 94: ("The movement of the rigaudon and of the bourrée.", "El movimiento del rigodón y de la bourrée."),
 95: ("Masculine rhyme (Chantez.) and feminine rhyme (Je chante.): the last stressed syllable falls on the first beat of the bar.", "Rima masculina (Chantez.) y rima femenina (Je chante.): la última sílaba acentuada cae en el primer tiempo del compás."),
 96: ("The four kinds of thirds and sixths: diminished, minor, major and augmented, each with its inversion. The sign before F in the last two pairs is read as a natural.",
      "Los cuatro géneros de terceras y de sextas: disminuida, menor, mayor y aumentada, cada una con su inversión. El signo ante el fa de los dos últimos pares se lee como becuadro."),
 97: ("Unison and octave, fifth and fourth, seventh and second in their different kinds; the alternatives marked ‘ou’ are left out.", "Unísono y octava, quinta y cuarta, séptima y segunda en sus diferentes géneros; se omiten las variantes marcadas «ou»."),
 98: ("The ‘augmented seventh’ between B♭ and A♯ that M. de Brossard gives.", "La «séptima aumentada» entre si♭ y la♯ que da M. de Brossard."),
 99: ("The chord of the seventh as M. de Brossard gives it (Dictionnaire, art. Settima), with his figures 7 6 4 2 1.", "El acorde de séptima tal como lo da M. de Brossard (Dictionnaire, art. Settima), con sus cifras 7 6 4 2 1."),
}
APPROX = {63, 67, 68, 69, 70, 71, 72, 73, 76, 77, 99} | set(range(78, 95))
UNIT = set(range(78, 95))
NOMUSIC = {44, 65}
for n, (en, es) in D.items():
    if n not in NOMUSIC:
        en += STD_EN; es += STD_ES
    if n in UNIT:
        en += UNIT_EN; es += UNIT_ES
    if n in APPROX:
        en += APPROX_EN; es += APPROX_ES
    L[str(n)] = {"en": en, "es": es}
json.dump(dict(sorted(L.items(), key=lambda kv: int(kv[0]))), open(P, "w"), ensure_ascii=False, indent=1)
print(len(L), "leyendas")

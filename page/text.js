// All words of the page, English and Japanese
const and = l => l.length > 1 ? l.slice(0, -1).join(', ') + ' and ' + l.at(-1) : '' + l[0];
const nb = (n, one, many) => n + ' ' + (n === 1 ? one : many);
export const TEXT = {
  en: {
    lead: 'The numbers from 1 to 225, and six switches. Press a number with a ring: all its multiples go dark.',
    left: (n, k) => k === 6 ? '48 lamps are left.' : k ? `${n} lamps are left.` : '224 lamps are lit.',
    took: (q, n, all) => n === all ? `${q} has put out ${nb(n, 'lamp', 'lamps')}.` : `${q} has put out ${nb(n, 'more lamp', 'more lamps')}. The other ${all - n} of its multiples were dark already.`, gave: (q, n) => n ? `Without ${q}, ${nb(n, 'lamp comes', 'lamps come')} back.` : `Without ${q}, nothing changes. Other switches hold its multiples dark.`,
    start: 'One for each number, except 1. Start where you like: the order makes no difference.', all: 'These are all the primes up to 225. Look at the diagonals.', not: n => n === 1 ? 'One of the lit lamps is not a prime. Can you find it?' : `${n} of the lit lamps are not primes. Which switch is missing?`,
    amp: (mA) => `The board takes ${mA} mA. A dark lamp takes more than a lit one: its current goes through the diode.`,
    n1: '1 is not a prime, so it has no lamp.', n1b: 'A prime has two divisors, 1 and itself. 1 has only one.',
    prime: n => `${n} is a prime.`, primeb: k => k ? 'It has the switch for its multiples. Its own lamp has no diode, so it stays lit.' : 'Its lamp has no diode. No switch can put it out.',
    comp: (n, f) => `${n} = ${f.join(' × ')}`, compb: (l, off) => `${['', '', 'Two', 'Three', 'Four'][l.length]} diodes, to the lines of ${and(l)}. ${off.length ? 'Now ' + and(off) + (off.length > 1 ? ' hold' : ' holds') + ' it dark.' : 'Any of these switches puts it out.'}`, comp1: (l, off) => `One diode, to the line of ${l[0]}. ${off.length ? 'That switch holds it dark now.' : 'That switch puts it out.'}`,
    bAll: 'All six, one by one', bNew: 'Start again', bJoin: 'Join the primes', bUnjoin: 'Hide the lines', vAll: 'Whole board', vClose: 'Closer', vBack: 'Behind', bPlay: 'Play the music', bStop: 'Stop the music', sOn: 'Clicks on', sOff: 'Clicks off', sw: 'The six switches',
    h1: 'How to touch it', touch: ['Press a number with a ring, or its button here. Press it again to take it back.', 'Press any other number to see its prime factors.', 'Drag to turn the board. Two fingers, or Ctrl and the wheel: closer.'],
    h2: 'What is going on', what: ['Around 240 BC Eratosthenes found the primes like this: take a number, and cross out all its multiples. What is never crossed out is a prime.', 'Here a diode does the crossing out. Every lamp has one diode for each of its prime factors. A switch connects the line of its number to the minus side. The diodes on that line then take the current away from their lamps.', 'Six switches are enough. The next prime is 17, and 17 × 17 is 289. That is more than 225.', 'In 1963 the mathematician Stanisław Ulam sat in a long and boring talk and wrote the numbers in <a href="https://mathshistory.st-andrews.ac.uk/Extras/Ulam_spiral">a spiral</a>. The primes lined up on diagonals. Part of this is understood. How many primes there are on such a line in the long run is still not proved.'],
    h4: 'The music behind', music: ['On the back each number is a bar, and each diode is a note. The six lines are 2, 3, 5, 7, 11 and 13.', 'A bar without a note is a prime. In the music the primes are the silences. (1 is silent too. It has no lamp.)'],
    h3: 'What this page is', page: ['The board is drawn from its KiCad files. Every press calculates the currents of all 224 lamps.', 'On the real board all multiples would go dark at once. Here they go one after the other, so that your eye can follow.', 'The real board has no sound. This page plays its score.', 'The circuit board is designed and checked on the computer. It has not been built yet.'],
  },
  ja: {
    lead: '1から225までの数と、6つのスイッチ。丸で囲んだ数を押すと、その倍数のランプが全部消えます。',
    left: (n, k) => k === 6 ? '48個のランプが残りました。' : k ? `${n}個のランプが残っています。` : '224個のランプがついています。',
    took: (q, n, all) => n === all ? `${q} の倍数が ${n}個 消えました。` : `${q} の倍数が、新しく ${n}個 消えました。あとの ${all - n}個は、もう消えていました。`, gave: (q, n) => n ? `${q} を戻すと、${n}個 がまたつきました。` : `${q} を戻しても、何も変わりません。ほかのスイッチが消しています。`,
    start: '1以外の数に、ひとつずつあります。どれから押しても、結果は同じです。', all: '225までの素数が、これで全部です。ななめの並びを見てください。', not: n => `ついているランプのうち、${n}個は素数ではありません。どのスイッチが足りないでしょう。`,
    amp: mA => `基板全体で ${mA} mA。消えたランプのほうが電気を使います。電流がダイオードのほうへ流れるためです。`,
    n1: '1 は素数ではないので、ランプがありません。', n1b: '素数は、1とその数自身の2つだけで割り切れる数です。1を割り切る数は、1つしかありません。',
    prime: n => `${n} は素数です。`, primeb: k => k ? '倍数を消すスイッチがあります。自分のランプにはダイオードがないので、ついたままです。' : 'ダイオードがつながっていないので、どのスイッチでも消えません。',
    comp: (n, f) => `${n} = ${f.join(' × ')}`, compb: (l, off) => `ダイオードは ${l.length}個。${l.join('、')} の線につながっています。${off.length ? 'いまは ' + off.join(' と ') + ' が消しています。' : 'どれか1つのスイッチで消えます。'}`, comp1: (l, off) => `ダイオードは1個。${l[0]} の線につながっています。${off.length ? 'いまはそのスイッチが消しています。' : 'そのスイッチで消えます。'}`,
    bAll: '6つを順番に押す', bNew: 'はじめから', bJoin: '素数を線で結ぶ', bUnjoin: '線を消す', vAll: '全体', vClose: '近くで', vBack: '裏側', bPlay: '曲を鳴らす', bStop: '曲を止める', sOn: 'カチッ音 あり', sOff: 'カチッ音 なし', sw: '6つのスイッチ',
    h1: 'さわり方', touch: ['丸で囲んだ数か、ここのボタンを押します。もう一度押すと、もとに戻ります。', 'ほかの数を押すと、何で割り切れるかがわかります。', '引っぱると基板が回ります。2本の指、または Ctrl とホイールで近づけます。'],
    h2: '何が起きているのか', what: ['紀元前240年ごろ、エラトステネスは素数をこうやって見つけました。数をひとつ選び、その倍数を全部消す。最後まで消されなかった数が素数です。', 'ここでは、ダイオードが消す役をします。どのランプにも、割り切れる素数ごとにダイオードが1個ずつあります。スイッチを入れると、その数の線がマイナス側につながり、線の上のダイオードが、ランプの分の電流を取ってしまいます。', 'スイッチは6つで足ります。次の素数は17で、17 × 17 は 289。225より大きいからです。', '1963年、数学者のスタニスワフ・ウラムは、長くて退屈な講演のあいだに、数を<a href="https://mathshistory.st-andrews.ac.uk/Extras/Ulam_spiral">うずまき</a>に書いてみました。すると素数が、ななめに並びました。一部は説明がついています。でも、その線の上にどれくらいの割合で素数が並びつづけるのかは、まだ証明されていません。'],
    h4: '裏側の楽譜', music: ['裏側では、数ひとつが1小節、ダイオード1個が音符1つです。6本の線は、2、3、5、7、11、13 です。', '音符のない小節が素数です。曲の中では、素数のところが無音になります。（1も無音です。ランプがありません。）'],
    h3: 'このページについて', page: ['基板の絵は KiCad の設計ファイルから作りました。押すたびに、224個のランプの電流を計算しています。', '本物の基板なら、倍数は一度に消えます。ここでは目で追えるように、順番に消しています。', '本物の基板から音は出ません。このページが楽譜を鳴らしています。', '基板は設計と、コンピューターでの確認まで終わっています。実物はまだ作っていません。'],
  },
};

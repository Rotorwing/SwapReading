const player = new Player();

function setTextArea(chapter){
    console.log(chapter)
    const textArea = document.querySelector('#text-area');
    while (textArea.firstChild){
        textArea.removeChild(textArea.firstChild);
    }

    let verseWrapper = createVerseWrapper();
    let currentVerse = 0;
    for(const chunk of chapter.chunks){

        if (chunk.verse != currentVerse){
            textArea.appendChild(verseWrapper);
            verseWrapper = createVerseWrapper(chunk.verse);
            currentVerse = chunk.verse
        }

        const chunkSpanEn = createChunkSpan(chunk, 'en');
        chunkSpanEn.innerText = chunk.getDisplayEn();
        verseWrapper.appendChild(chunkSpanEn);


        const chunkSpanFr = createChunkSpan(chunk, 'fr');
        chunkSpanFr.innerText = chunk.getDisplayFr();
        verseWrapper.appendChild(chunkSpanFr);
    }

    textArea.appendChild(verseWrapper);
}


function createVerseWrapper(verseNumber){
    const verseWrapper = document.createElement('p');
        verseWrapper.classList.add('verse')
    if(verseNumber > 0){
        verseWrapper.appendChild(createVerseNumberSpan(verseNumber))
    }else{
        verseWrapper.classList.add('verse-intro')
    }
    return verseWrapper;
}


function createChunkSpan(chunk, lang='en'){
    const id = (lang === 'en') ? chunk.getEnID() : chunk.getFrID();
    const chunkSpan = document.createElement('span');
    chunkSpan.classList.add('chunk');
    chunkSpan.classList.add(lang);
    chunkSpan.id = id;
    chunkSpan.addEventListener('click', () => {
        document.getElementsByClassName('control-button playpause')[0].classList.replace('play', 'pause');
        player.playChapter(chapter, id);
    });
    return chunkSpan;
}

function createVerseNumberSpan(verseNumber){
    const vnSpan = document.createElement('span');
    vnSpan.classList.add('verse-number')
    vnSpan.innerText = verseNumber+"."
    return vnSpan;
}

async function loadChapter(chapterNumber){
    let chapter = await player.loadChapter(chapterNumber);
    setTextArea(chapter);
    return chapter;
}

var currentHighlight = null;

function setHighlight(id){
    if (currentHighlight){
        currentHighlight.classList.remove('highlight')
    }
    const newEl = document.getElementById(id);
    if(!newEl){ return -1; }
    newEl.classList.add('highlight');
    currentHighlight = newEl;
}

function onPlayPauseClick(element){
    if (element.classList.contains('play')){
        element.classList.replace('play', 'pause');
        play();
    }else{
        element.classList.replace('pause', 'play');
        pause();
    }
}
function pause(){
    player.pause();
}

function play(){
    player.resume();
}

player.onPlayChunkCallback = (id) => {
    console.log("onPlayChunkCallback", id);
    setHighlight(id);
}
// let chapter;
// let ad1;
// let ad2;

// loadChapter(2).then((ch) => {
//     chapter = ch;
//     loader.loadChunkAudio(chapter.chunks[5]).then(([a1,a2]) => {
//         ad1 = a1;
//         ad2 = a2;
//     });
// });

let chapter;

loadChapter(2).then((ch) => {
    chapter = ch;
    // loader.
});
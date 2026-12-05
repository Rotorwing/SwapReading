class Player {
    constructor() {
        this.audioBasePath = '/SwapReading/audio/chunks/'

        this.audioStorage = []
        this.audioStorageIndex = 0;
        this.preloadCount = 4;

        this._buildAudioStorage(10);

        this.activeChapter = null;
        this.activeReadMode = 'mixed';
        // this.activeVerse = null;
        // this.activeChunk = null;

        this.chunkPlaylist = [];
        this.activeAudioFile = null;

        this.onPlayChunkCallback = null;
        this.onChunkDoneCallback = null;
    }

    _incrementStorageIndex(){
        const old = this.audioStorageIndex;
        this.audioStorageIndex = (this.audioStorageIndex + 1) % this.audioStorage.length;
        return old
    }

    _buildAudioStorage(count){
        for(let i = 0 ; i < count; i ++){
            this.audioStorage.push(new AudioFile(null))
        }
    }

    getLoadedAudioFileById(id){
        for(const file of this.audioStorage){
            if(file.id === id){
                return file
            }
        }
        return null;
    }
    async getAudioFileById(id){
        let loaded = this.getLoadedAudioFileById();
        if (loaded){
            return Promise.resolve(loaded);
        }
        return this._fetchAudioFile(id);
    }

    async loadChunkAudio(chunk){
        return await Promise.all([
            this._fetchAudioFile(chunk.getEnID()),
            this._fetchAudioFile(chunk.getFrID())
        ]);
    }

    async preloadFromPlaylist(){
        let promises = []
        for(let i = 0; i < this.preloadCount && i < this.chunkPlaylist.length; i++){
            const id = this.chunkPlaylist[i];
            promises.push(this.getAudioFileById(id));
        }
        return Promise.all(promises);
    }

    async loadChapter(chapterNumber) {
        try {
            const chapterStr = chapterNumber.toString().padStart(2, '0')
            const response = await fetch("/SwapReading/chapters_chunked/chapter"+chapterStr);
            if (!response.ok) throw new Error(`HTTP ${response.status}`);
            return await response.text().then((text) => {
                return new Chapter(text)
            });
        } catch (error) {
            console.error(error);
        }
    }

    async _fetchAudioFile(id){
        const audioFile = this.audioStorage[this._incrementStorageIndex()];
        audioFile.id = id;
        audioFile.load(this.audioBasePath+id+'.mp3')
        
        return new Promise((resolve, reject) => {
            audioFile.audio.addEventListener("canplay", (event) => {
                audioFile.loaded=true
                resolve(audioFile)
            });
        });
    }

    _addDefaultEndListener(audioFile){
        //.addEndListener(
        audioFile.onEndCallback = (()=> {
            this.playNext();
            this._callCallback(this.onChunkDoneCallback);
        }).bind(this);
    }

    _callCallback(callback, ...args){
        if (callback){
            callback(...args);
        }
    }

    _playFile(audioFile){
        this.activeAudioFile && this.activeAudioFile.pause();
        this.activeAudioFile = audioFile;
        this._addDefaultEndListener(audioFile);
        audioFile.play();
    }

    async playChapter(chapter, startId){
        this.activeChapter = chapter;
        let ids = chapter.getPlayOrder(this.activeReadMode);

        if(startId){
            let index = ids.indexOf(startId);
            if (index == -1){ throw Error("start id:"+startId+"not found in "+ids) }
            ids = ids.slice(index);
        }

        this.chunkPlaylist = ids;
        // console.log("playChapter", chapter, startId, this.chunkPlaylist);

        this.playNext();
    }

    async playNext(){
        const nextId = this.chunkPlaylist.shift();
        if(nextId){
            const nextFile = await this.getAudioFileById(nextId);
            this._addDefaultEndListener(nextFile);

            this._callCallback(this.onPlayChunkCallback, nextFile.id);
            this._playFile(nextFile);

            this.preloadFromPlaylist();
        }
    }

    pause(){
        if(this.activeAudioFile){
            this.activeAudioFile.pause();
        }
    }

    resume(){
        if(this.activeAudioFile){
            this.activeAudioFile.play();
        }
    }
}

class Chapter {
    constructor(fileText){
        this.chunks = []

        this.playOrder_en = []
        this.playOrder_fr = []
        this.playOrder_mixed = []

        for(const line of fileText.split("\n")){
            if (line.length < 2){ continue }
            this.chunks.push(Chunk.fromDataString(line));
        }

        this._buildPlayOrder();
    }

    _buildPlayOrder(){
        for(let chunk of this.chunks){
            let enId = chunk.getEnID();
            let frId = chunk.getFrID();

            this.playOrder_en.push(enId);
            this.playOrder_fr.push(frId);

            this.playOrder_mixed.push(enId);
            this.playOrder_mixed.push(frId);

        }
    }

    getPlayOrder(mode){
        switch (mode) {
            case 'en':
                return this.playOrder_en;
            case 'fr':
                return this.playOrder_fr;
            default:
                return this.playOrder_mixed;
        }
         
    }

    getIdAfter(id, mode){
        const src = this.getPlayOrder(mode);

        for(let i = 0; i < src.length-1; i++){
            if (src[i] === id){
                return src[i+1];
            }
        }
        return null;
    }
}

class Chunk {
    constructor(chapter, verse, chunkNumber, text_en, text_fr){
        this.chapter = chapter;
        this.verse = verse;
        this.chunkNumber = chunkNumber;
        this.text_en = text_en;
        this.text_fr = text_fr;
    }

    getDisplayEn(){
        return this._toDisplayText('text_en');
    }

    getDisplayFr(){
        return this._toDisplayText('text_fr');
    }

    getId(){
        // return this.chapter.toString().padStart(2, '0')
        return this.chapter+'_'+this.verse+'_'+this.chunkNumber;
    }

    getEnID(){
        return this.getId()+'_en';
    }
    getFrID(){
        return this.getId()+'_fr';
    }

    _toDisplayText(key){
        const text = this[key]
        const regex = /\[([^\]]+)\]\([^)]+\)/g;
        let output = text.replace(regex, '$1');
        return output
    }

    static fromDataString(line){
        const parts = line.trim().split('|');
        const details = parts[0].split('_');

        const new_chunk = new Chunk(parseInt(details[0]),
                                    parseInt(details[1]),
                                    parseInt(details[2]),
                                    parts[1],
                                    parts[2]);
        return new_chunk

    }
}

class AudioFile{
    constructor(id){
        this.loaded = false;
        this.id = id;
        this.audio = new Audio();
        this.audio.addEventListener("ended", this._endCallback.bind(this))

        this.endListeners = []
        this.onEndCallback = null;
    }

    clearListeners(){
        this.endListeners = [];
    }

    load(src){
        this.audio.setAttribute('src', src)
        this.audio.load()
        this.clearListeners();
    }

    play(){
        this.audio.play();
    }

    pause(){
        this.audio.pause();
    }

    addEndListener(callback){
        this.endListeners.push(callback);
    }

    _endCallback(event){
        for(let listener of this.endListeners){
            listener(this);
        }
        if(this.onEndCallback){
            this.onEndCallback(this);
        }
    }
}
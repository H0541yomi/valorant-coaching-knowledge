// Read the visible transcript in a single caller-owned incognito preview tab.
/** Collect one rendered transcript and persist only validated, time-ordered segments. */
async function collectPanel(tabId, coach, videoId, navigate = true) {
    if (!/^(bonkar|dopai|charlatan)(\/supplemental)?$/.test(coach) || !/^[\w-]{11}$/.test(videoId)) throw Error("Invalid destination")
    const destination = "coaches/" + coach + "/captions/" + videoId + ".json"
    /** Evaluate a DOM operation only in this preview tab. */
    async function readPanel(expression) {
        const result = await tools.mcp__t3_code__preview_evaluate({tabId, expression})
        if (!result.structuredContent) throw Error(result.content[0].text.slice(0,180))
        return result.structuredContent.value
    }
    if (navigate) {
        const result = await tools.mcp__t3_code__preview_navigate({tabId, url:"https://www.youtube.com/watch?v="+videoId, readiness:"domContentLoaded"})
        if (result.isError) return "navigation_error"
    }
    const panelState = await readPanel(`(async()=>{
        let clicked = false
        for(let attempt=0;attempt<50;attempt++){
            document.querySelector('video')?.pause()
            if (/sign in to confirm|sign in to watch|too many requests|unusual traffic|429 Too Many|confirm you.re not a bot/i.test(document.body.innerText.slice(0,1500))) return "access_limit"
            const segments = document.querySelectorAll('transcript-segment-view-model')
            if (segments.length) return segments.length
            if (!clicked) {
                const button = Array.from(document.querySelectorAll("button")).find(element=>element.innerText.trim()==="Show transcript")
                if (button) {
                    document.querySelector('#expand')?.click()
                    button.click()
                    clicked = true
                }
            }
            await new Promise(resolve=>setTimeout(resolve,220))
        }
        return clicked?"empty_panel":"no_panel"
    })()`)
    if (typeof panelState !== "number") return panelState
    const rows = []
    for (let offset=0;offset<panelState;offset+=130) {
        const chunk = await readPanel(`Array.from(document.querySelectorAll("transcript-segment-view-model")).slice(${offset},${offset+130}).map(element=>({start:element.firstElementChild.innerText.split(":").reduce((seconds,part)=>seconds*60+Number(part),0),text:element.querySelector("span")?.innerText?.trim() || ""}))`)
        if (!Array.isArray(chunk)) return "read_error"
        rows.push(...chunk)
    }
    if (rows.length!==panelState || rows.some((row,position)=>!Number.isFinite(row.start)||row.start<0||!row.text||(position && rows[position-1].start>row.start))) return "invalid_segments"
    if (!await readPanel(`new URL(location.href).searchParams.get('v')==='${videoId}' && document.querySelectorAll('transcript-segment-view-model').length===${panelState}`)) return "mismatch"
    const serialized = JSON.stringify(rows)
    for (let offset=0;offset<serialized.length;offset+=22000) {
        let chunk = serialized.slice(offset,offset+22000)
        if (/[\uD800-\uDBFF]$/.test(chunk)) {chunk=chunk.slice(0,-1);offset--}
        const quoted = "'" + chunk.replaceAll("'","'\\''") + "'"
        const result = await tools.exec_command({cmd:"printf '%s' "+quoted+(offset>0?" >> ":" > ")+destination+".part"})
        if (result.exit_code) throw Error("Write failed")
    }
    const saved = await tools.exec_command({cmd:"mv "+destination+".part "+destination})
    if (saved.exit_code) throw Error("Save failed")
    return rows.length
}

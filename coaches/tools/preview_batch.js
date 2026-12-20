/** Run from the project root inside functions.exec. Use one fresh incognito tab and close it on exit. */
async function previewBatch(limit = 720, tab = "videos") {
    if (!["videos", "shorts", "streams"].includes(tab)) throw Error("Unrecognized tab")
    const status = await tools.mcp__t3_code__preview_status({})
    if (!status.structuredContent?.profiles?.some(profile=>profile.id==="incognito" && profile.incognito)) throw Error("No incognito profile")
    const pending = await tools.exec_command({cmd:'project="$PWD"; cd /tmp; python3 -I "$project/coaches/tools/queue.py" '+tab,max_output_tokens:50000})
    if (pending.exit_code) throw Error("Could not read pending queue")
    const queue = JSON.parse(pending.output).slice(0,limit)
    if (!queue.length) return 0
    const source = await tools.exec_command({cmd:"cat coaches/tools/panel.js"})
    const collectPanel = eval("("+source.output+")")
    const opened = await tools.mcp__t3_code__preview_open({profileId:"incognito",open:false,reuseExistingTab:false})
    const tabId = opened.structuredContent?.tabId
    if (!tabId) throw Error("No tab opened")
    let collected = 0
    let failures = 0
    try {
        for (const [coach,videoId] of queue) {
            const status = await collectPanel(tabId,coach,videoId)
            if (typeof status === "number") {
                collected++
                failures = 0
                if (collected%25===0) text({collected,videoId})
            } else {
                failures++
                text({coach,videoId,status})
                if (!/^[a-z_]+$/.test(status)) throw Error("Unrecognized failure")
                await tools.exec_command({cmd:"echo "+coach+" "+videoId+" "+status+" >> coaches/tools/panel.log"})
                if (status==="access_limit" || failures>=3) break
                await new Promise(resolve=>setTimeout(resolve,4000*failures))
            }
            await new Promise(resolve=>setTimeout(resolve,750))
        }
    } finally {
        await tools.mcp__t3_code__t3_preview_close({tabId})
    }
    return collected
}

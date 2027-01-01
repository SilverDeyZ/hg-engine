local dir = assert(os.getenv("PKHG_TEST_OUTPUT"),"No test output dir")
local f = assert(io.open(dir.."/result.txt","w"))
local function log(text) f:write(text.."\n"); f:flush(); print(text) end
local function run()
    log("system="..emu.getsystemid())
    assert(emu.getsystemid()=="NDS","Expected NDS")
    local domains=memory.getmemorydomainlist()
    local found=false
    for _,d in ipairs(domains) do
        log("domain="..d)
        if d=="ARM9 System Bus" then found=true end
    end
    assert(found,"ARM9 System Bus missing")
    local bus="ARM9 System Bus"
    client.speedmode(400)
    for i=1,720 do
        emu.frameadvance()
        if i==120 or i==360 or i==720 then
            log("frame="..emu.framecount()..",arm9="..memory.read_u32_le(0x02000000,bus))
            client.screenshot(dir.."/frame-"..i..".png")
        end
    end
    local base=emu.framecount()
    assert(savestate.save(dir.."/smoke.State",true),"save failed")
    for i=1,60 do emu.frameadvance() end
    assert(emu.framecount()==base+60)
    assert(savestate.load(dir.."/smoke.State",true),"load failed")
    assert(emu.framecount()==base,"savestate frame not restored")
    -- Probe the upstream hg-engine test communication hole, then restore original value.
    local a=0x02FFF81C
    local old=memory.read_u32_le(a,bus)
    memory.write_u32_le(a,0x5A17C0DE,bus)
    assert(memory.read_u32_le(a,bus)==0x5A17C0DE,"ARM9 write/read mismatch")
    memory.write_u32_le(a,old,bus)
    assert(memory.read_u32_le(a,bus)==old,"ARM9 restore failed")
    log("PASS")
end
local ok,err=pcall(run)
if not ok then log("FAIL: "..tostring(err)) end
f:close()
client.exit()

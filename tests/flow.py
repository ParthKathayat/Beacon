import asyncio;from playwright.async_api import async_playwright;from pw import *  # serves three.js from node_modules
U='http://127.0.0.1:8124/index.html'
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=ARGS)
        for n,w,h in (('desktop',1440,900),('phone',390,844)):
            c=await b.new_context(viewport={'width':w,'height':h});await cdn(c);g=await c.new_page();E=[];g.set_default_timeout(9000)
            g.on('pageerror',lambda e:E.append(str(e)[:200]))
            R=[]
            async def T(s):return (await g.inner_text(s)).replace('\n',' ')
            def ok(l,v):R.append(('ok  ' if v else 'FAIL')+' '+l)
            K=lambda a,v=None:f'[data-do="{a}"]'+(f'[data-v="{v}"]' if v is not None else '')
            async def go(r):
                await g.evaluate(f"location.hash='{r}'");await g.wait_for_timeout(250)
            async def toast():return await T('#toast')
            await g.goto(U);await g.wait_for_function('window.Car&&Car.ready',timeout=60000)
            # website
            await g.evaluate("pull.value=100;pull.dispatchEvent(new Event('input'))");await g.wait_for_timeout(1500);ok('hero opens',await g.get_attribute('.hero','data-open')=='1');await g.screenshot(path=f'/tmp/f_{n}_apart.png')
            await g.click('#pull-l');await g.wait_for_timeout(2600);ok('hero closes by label',await g.get_attribute('.hero','data-open')=='0')
            await g.evaluate("trip.value=20;trip.dispatchEvent(new Event('input'))");ok('trip 20 hides flag',await g.is_hidden('#flag'));await g.click('#play');await g.wait_for_timeout(3000);ok('play passes 24',await g.is_visible('#flag'));await g.click('#play')
            await g.click('#replies button:has-text("What is")');await g.wait_for_timeout(500);await g.click('#replies button:has-text("Hold a slot")');await g.wait_for_timeout(500);await g.click('#replies button:has-text("Saturday")');await g.wait_for_timeout(500);ok('chat holds slot','Saturday, 10:00' in await T('#thread'))
            await g.click('#plates button >> nth=3');ok('plate swap','DL 3C' in await T('#big'))
            await g.evaluate("document.querySelector('#cabs-n').value=300;document.querySelector('#cabs-n').dispatchEvent(new Event('input'))");ok('price 300 '+await T('#total'),(await g.evaluate("total.getBoundingClientRect().right<=innerWidth")))
            await g.evaluate("scrollTo(0,0)");await g.click('.nav .btn');await g.wait_for_timeout(500);ok('open app',await g.is_visible('.rows'))
            # fleet
            ok('fleet 3 need','Three' in await T('h1 >> visible=true'))
            await g.click(K('filter','ok'));ok('filter 3',await g.locator('.rows li').count()==3);await g.click(K('filter','all'))
            await g.click('.rows .hit >> nth=1');ok('select cab','11.9' in await T('.info'))
            await g.click(K('book','RJ 15 AB 1234'));await g.click('dialog .pills label:has-text("City")');await g.click('dialog [type=submit]');ok('booked: '+await toast(),'City Motors' in await T('.rows'))
            await g.click('.rows '+K('check','RJ 15 AB 1234'));await g.click('dialog [type=submit]');ok('check: '+await toast(),'Two cabs' in await T('#view h1') and '3 right' in await T('.foot'))
            # add a cab
            await g.click(K('addcab'));await g.click('dialog [type=submit]');ok('add errors',await g.locator('dialog .err:not(:empty)').count()==5)
            for k,v in(('id','rj 14 tx 0042'),('car','Tigor'),('year','2023'),('driver','Meera'),('odo','24000')):await g.fill('#ad-'+k,v)
            await g.click('dialog [type=submit]');await g.click(K('addcode'));await g.click('dialog [type=submit]');await g.wait_for_selector(K('addend'),timeout=8000);await g.click(K('addend'));ok('cab added',await g.locator('.rows li').count()==7)
            await go('trips');ok('new cab has no trips','No trips yet' in await T('#view'))
            await go('claims');await go('cab');await g.click(K('remove'));await g.wait_for_timeout(300);ok('removed',await g.locator('.rows li').count()==6);await g.click('#toast button');ok('undo',await g.locator('.rows li').count()==7)
            await g.evaluate("S.cur='RJ 15 AB 1234';save()")
            # cab
            await go('cab');await g.click(K('engine'));await g.wait_for_timeout(9000);sp=await T('#lv-v strong');ok('engine runs '+sp+' '+await T('#lv-temp strong'),sp!='0 km/h');await g.screenshot(path=f'/tmp/f_{n}_cab.png');await g.click(K('engine'))
            await g.click(K('replaced','Air filter'));ok('replaced','15,000 km left' in await T('.wear'));await g.click(K('addservice'));await g.click('dialog [type=submit]');ok('service error',await T('#e-sv-w')!='');await g.fill('#sv-w','<b>Pads</b>');await g.click('dialog [type=submit]');ok('service escaped','<b>Pads</b>' in await T('.log'))
            await g.click(K('paper','4'));ok('paper','Pollution' in await T('dialog'));await g.click('dialog '+K('remind'));ok('remind','Reminder' in await toast())
            # diagnosis
            await go('diagnosis');ok('fixed cab is fine','Nothing' in await T('#view h1'))
            for k,t in(('heat','Overheating'),('battery','Weak battery'),('air','Leaking air hose')):
                await g.click(K('break',k));await g.wait_for_timeout(200);ok('break '+k+': '+await toast(),t in await T('.detail'))
            await g.wait_for_timeout(1200);await g.screenshot(path=f'/tmp/f_{n}_diag.png')
            await g.click(K('scan'));await g.wait_for_timeout(1500);await g.screenshot(path=f'/tmp/f_{n}_scan.png');await g.wait_for_selector('.diag:not(.busy)',timeout=60000);ok('scan: '+await toast(),'Found' in await toast())
            await g.click(K('part','battery'));ok('part','Holding its charge' in await T('.detail'))
            await g.click(K('alerts'));ok('alert text','leaking air hose' in await T('dialog'));await g.click('.close-x')
            await g.click(K('settings'));await g.select_option('#st-lang','hi');await g.click('dialog [type=submit]');await g.click(K('break','heat'));await g.click(K('alerts'));ok('hindi alert','इंजन' in await T('dialog'));await g.click('.close-x')
            # trips
            await go('trips');await g.click('.tl button >> nth=0');ok('trip opens',await g.is_visible('.more .area'));await g.click(K('alltrips'));ok('38 trips',await g.locator('.tl>li').count()==38);await g.select_option('#pick','UP 16 DT 2290');ok('switch cab','Dinesh' in await T('.head'));print('   score',await T('.facts .lead'));await g.select_option('#pick','RJ 15 AB 1234')
            # claims
            await go('claims');await g.click(K('clip','crash'));await g.wait_for_timeout(300);await g.click('#reel-b');await g.wait_for_timeout(3000);await g.screenshot(path=f'/tmp/f_{n}_clip.png');ok('clip moves',float(await g.input_value('#reel-r'))>1);await g.click('.close-x')
            await g.click(K('file','crash'));await g.click('dialog [type=submit]');ok('claim errors',await g.locator('dialog .err:not(:empty)').count()==2);await g.fill('#cm-amt','42000');await g.fill('#cm-note','The car ahead braked.');await g.click('dialog [type=submit]');await g.wait_for_selector('.seal');ok('sealed',True);await g.click('dialog '+K('openclaim'));await g.wait_for_timeout(400)
            ok('insurer sees claim','42,000' in await T('.side'));ok('seal ok','matches' in await T('.sealed'));await g.click(K('tamper'));await g.wait_for_timeout(300);ok('tamper breaks','broken' in await T('.sealed') and await g.is_disabled(K('approve')));await g.screenshot(path=f'/tmp/f_{n}_tamper.png')
            await g.click(K('tamper'));await g.wait_for_timeout(200);ok('restored','matches' in await T('.sealed'));await g.click(K('watch'));await g.wait_for_timeout(200);await g.click('.close-x')
            await g.click(K('dispute'));await g.click('dialog [type=submit]');ok('dispute needs reason',await T('#e-ds')!='');await g.click(K('reason')+' >> nth=0');await g.click('dialog [type=submit]');ok('disputed','Disputed' in await T('.decided'))
            await go('claims');ok('owner sees reason','speed doesn' in await T('.mine'));await g.click(K('answer'));await g.fill('#rp','Photos attached.');await g.click('dialog [type=submit]');ok('answered','Being reviewed' in await T('.mine'))
            await go('insurer-claims');cid=await g.evaluate("S.claims[0].id");await g.select_option('#claim-pick',cid);await g.click(K('approve'));await g.click(K('paid'));ok('paid','Paid' in await T('.decided'))
            # sharing
            await go('sharing');await g.click('form.ask [type=submit]');ok('share: '+await toast(),'Sharing until' in await toast());await go('customers');await g.fill('#find','swift');ok('insurer sees score','Not shared' not in await T('tbody tr >> nth=0'));await g.click(K('peek'));ok('trips hidden','Not shared' in await T('dialog'));await g.click('.close-x');await g.fill('#find','');await g.click(K('risk','High'));ok('risk filter',await g.locator('tbody tr').count()>=1);await g.click(K('risk','all'))
            await go('sharing');await g.click(K('revoke')+' >> nth=0');await go('customers');ok('revoked hides it',(await T('tbody')).count('Not shared')>8)
            # requests
            await go('requests');await g.click(K('ask','')+' >> nth=0');await g.select_option('#nq-c','UP 32 KL 6640');await g.click('dialog [value=sent]');ok('request needs why',await T('#e-nq-w')!='');await g.fill('#nq-w','Quote');await g.click('dialog [value=sent]');await g.wait_for_timeout(4200);ok('sample answers','Agreed' in await T('.reqs li >> nth=0'))
            await g.click(K('ask','')+' >> nth=0');await g.select_option('#nq-c','HR 55 T 4821');await g.fill('#nq-w','Renewal');await g.click('dialog [value=sent]');await g.click(K('side','fleet'));await go('sharing');ok('owner gets request','HR 55 T 4821' in await T('form.ask'));await g.click(K('deny'));ok('deny','said no' in await toast())
            # pricing
            await go('pricing');a=await T('#prev .note');await g.fill('#p-base','15000');ok('price moves',a!=await T('#prev .note'));await g.click('label.sw:has(#p-night)');await g.click(K('publish'));ok('published','Published today' in await T('#view'));await go('sharing');
            await g.click(K('settings'));
            await g.reload();await g.wait_for_timeout(500);ok('survives refresh',await g.evaluate("S.pub.base")==15000)
            await g.click(K('settings'));await g.click('dialog '+K('reset'));ok('reset',await g.evaluate("S.pub.base")==12000 and await g.locator('.rows li').count()==6)
            await g.click('.bar .brand');await g.wait_for_timeout(400);ok('back to website',await g.is_visible('.hero'))
            await g.keyboard.press('Tab')
            print('==',n,sum(r.startswith('ok') for r in R),'of',len(R));print('\n'.join(r for r in R if n=='desktop' or r.startswith('FAIL')));print('errors',E);await c.close()
        await b.close()
asyncio.run(main())

import re,os
NM='node_modules/three/'
async def cdn(ctx):
    async def h(r):
        p=NM+re.sub(r'^https://cdn.jsdelivr.net/npm/three@[^/]+/','',r.request.url)
        await r.fulfill(path=p,content_type='text/javascript',headers={'access-control-allow-origin':'*'}) if os.path.exists(p) else await r.abort()
    await ctx.route('https://cdn.jsdelivr.net/**',h)
ARGS=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']

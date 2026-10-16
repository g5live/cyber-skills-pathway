import json
import base64
from pathlib import Path
from flask import Blueprint, render_template, abort, make_response, request
resources=Blueprint('resources',__name__)
ROOT=Path(__file__).resolve().parents[1]
def standalone_css():
    css=(ROOT/'static/pathway.css').read_text()
    for font in (ROOT/'static/fonts').glob('*.ttf'):
        css=css.replace('/static/fonts/'+font.name,'data:font/ttf;base64,'+base64.b64encode(font.read_bytes()).decode())
    return css

@resources.route('/resources')
def index():return render_template('resources.html',guides=json.loads((ROOT/'data/guides.json').read_text()))
@resources.route('/resources/<slug>')
def guide(slug):
    manifest=json.loads((ROOT/'data/guides.json').read_text())
    entry=next((x for x in manifest if x['slug']==slug),None)
    if not entry:abort(404)
    data=json.loads((ROOT/'data/guides'/ (slug+'.json')).read_text())
    if request.args.get('download')=='1':
        response=make_response(render_template('guide_download.html',guide=data,css=standalone_css(),logo=__import__('base64').b64encode((ROOT/'static/brand/g5-mark.png').read_bytes()).decode()))
        response.headers['Content-Disposition']='attachment; filename="g5live-'+slug+'-reference.html"'
        return response
    return render_template('guide.html',guide=data,entry=entry)

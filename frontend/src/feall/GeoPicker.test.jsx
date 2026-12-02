import {render,screen,fireEvent,waitFor,cleanup} from '@testing-library/react';
import {afterEach,it,expect,vi} from 'vitest';
const clicks=vi.hoisted(()=>({handler:null}));
vi.mock('./mapUtils',async importOriginal=>{
 const actual=await importOriginal();
 const group={clearLayers(){},addTo(){return this}};
 const L={map:()=>({setView(){return this},on(event,handler){if(event==='click')clicks.handler=handler;return this},invalidateSize(){},remove(){}}),
  tileLayer:()=>({addTo(){}}),featureGroup:()=>group,circleMarker:()=>({addTo(){}}),polyline:()=>({addTo(){}}),polygon:()=>({addTo(){}})};
 return {...actual,loadLeaflet:async()=>L};
});
import App from './App';
afterEach(()=>{cleanup();vi.unstubAllGlobals();window.location.hash='';});

it('fills a device location by clicking on the map instead of typing GeoJSON',async()=>{
 vi.stubGlobal('fetch',vi.fn(async(raw)=>{
  const url=new URL(raw);let data;
  if(url.pathname.endsWith('/auth/session/'))data={authenticated:true};
  else if(url.pathname.endsWith('/auth/context/'))data={authenticated:true,role:'EDITOR',departments:[{id:7,name:'North',organisation:'Water',writable:true}],permissions:{manage_catalogs:false,manage_api_keys:false,manage_users:false}};
  else data={count:0,results:[]};
  return {ok:true,status:200,json:async()=>data};
 }));
 render(<App/>);await screen.findByRole('button',{name:'Profile menu'});
 fireEvent.click(screen.getByRole('link',{name:'Physical Devices',exact:true}));
 fireEvent.click(await screen.findByRole('button',{name:/^\+ Add/}));
 fireEvent.click(screen.getByRole('button',{name:'Pick on map'}));
 expect(screen.getByRole('dialog',{name:'Select location on map'})).toBeInTheDocument();
 await waitFor(()=>expect(clicks.handler).toBeTypeOf('function'));
 clicks.handler({latlng:{lat:35.1856,lng:33.3823}});
 fireEvent.click(screen.getByRole('button',{name:'Use location'}));
 const location=screen.getByRole('dialog',{name:'Create record'}).querySelectorAll('textarea')[1];
 expect(JSON.parse(location.value)).toEqual({type:'Point',coordinates:[33.3823,35.1856]});
 expect(screen.queryByRole('dialog',{name:'Select location on map'})).not.toBeInTheDocument();
});

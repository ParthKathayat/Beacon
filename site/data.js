// Real data: car 478 of the Vehicle Energy Dataset (Ann Arbor, US, 2017-18). Extra fuel the engine adds, in percent, one value per trip.
const TRIPS=[9.4,10.9,10.3,10.7,11.5,9.6,11.9,10.7,13.1,8.6,8.9,9.8,10.7,10.2,13.9,11.9,11.7,12.7,9.8,12.7,13.5,11.2,8.6,8.6,8.6,7.4,9.2,10.2,9.2,8.8,10.5,8.6,7.6,7.0,9.2,9.6,9.1,9.4,5.9,10.5,10.0,14.3,18.8,17.6,15.4,14.8,13.7,14.5,19.7,20.3,25.3,24.6,12.0,17.6,27.0,18.2,19.3,34.3,17.0,19.8,14.8,18.4,22.7,22.1,10.5,22.0,18.9,17.8,20.7,23.8,22.9,20.7,10.2,7.1,21.5,21.2,15.8,18.6,25.6,13.9,16.5,28.9,18.2,18.1,22.7,15.4,17.8,25.2,18.0,20.5,18.8,32.0,25.8,11.1,16.3,27.3,24.0,18.6,35.4,16.0,17.2,14.7,17.6,13.4,16.8,17.6,21.3,24.2,29.2,31.6,19.3,18.2,14.8,16.9,16.0,22.9];
// The typical value over the last five trips, which is what Beacon follows.
const TYP=[9.4,10.2,9.4,10.3,10.9,10.9,11.3,10.9,11.3,10.7,10.7,10.0,9.9,9.6,11.0,11.6,12.0,12.7,12.8,12.6,12.6,12.3,12.0,11.2,9.8,9.4,8.6,9.5,9.2,9.2,9.4,9.4,9.0,8.4,8.8,8.6,8.2,9.0,9.1,9.6,9.7,10.2,11.1,14.3,15.6,16.0,16.0,14.8,14.8,15.4,18.5,19.6,19.7,19.0,24.5,19.6,18.7,20.6,19.9,19.7,19.7,18.4,17.2,19.3,18.2,20.5,20.2,19.6,19.8,21.1,21.1,21.3,21.1,19.8,18.8,18.8,15.9,18.8,19.7,19.3,16.5,18.1,17.8,17.4,18.8,18.7,17.8,18.8,18.2,18.9,20.1,20.5,21.2,20.0,19.0,18.8,18.7,16.8,20.5,20.1,18.6,17.3,17.0,16.2,16.2,16.6,17.4,18.6,20.0,22.0,22.9,22.5,19.0,17.9,16.9,16.5];
const DAYS=[11,12,13,15,19,25,28,30,33,38,42,42,43,44,44,45,45,46,52,54,54,55,56,60,61,63,63,65,66,67,69,70,71,73,73,74,79,80,89,90,92,93,95,104,105,107,108,121,121,125,126,127,128,130,136,136,146,148,154,157,158,159,161,161,162,165,168,169,171,173,173,190,193,195,196,196,198,201,205,205,206,207,211,212,213,213,218,220,221,223,225,228,230,232,233,238,239,239,240,241,242,243,243,246,248,250,251,254,254,255,259,259,259,280,283,285];
// What Beacon learned was normal for this car, the trip that raised the alert, and how many trips it learns from.
const OWN_LO=6.1,OWN_HI=12.4,ALERT=45,LEARN=25;
// Real data: how far each of the 151 cars moved from its own normal, as a percentage of the distance that raises an alert. Sorted.
const CARS=[0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,2,12,15,17,22,25,26,27,30,30,33,33,33,33,35,36,36,37,37,38,38,38,38,38,39,40,40,41,42,42,43,43,43,45,45,47,48,48,48,49,49,49,50,50,51,51,52,52,52,53,54,54,54,54,55,56,58,59,60,60,61,62,62,63,64,64,65,66,67,67,68,68,69,72,73,75,76,76,77,77,78,78,78,78,80,80,80,81,81,83,83,83,83,83,84,85,86,86,87,88,89,90,91,91,92,92,93,94,95,99,99,99,104,107,108,111,128,135,139,146,166,233,234];
// Test results from model/final_results.json: percent caught within ten trips, and how often the cause was named right, unsure or wrong.
const TESTS={leak:{n:'Air leak',u:' mm',s:[2,3,4,6],p:[29,86,100,100],why:[85,10,5]},low:{n:'Air sensor reads low',u:'%',s:[5,10,15],p:[52,97,99],why:[93,6,1]},high:{n:'Air sensor reads high',u:'%',s:[5,10,15],p:[33,74,87],why:[99,0,1]}};
const TEAM=[['Parth Kathayat','parth'],['Shireen Kar','shireen'],['Hem Shah','hem']];

// Everything below is sample data for the demo.
const PARTS=[
 {id:'hose',name:'Air hose',read:'Fuel correction',val:2.3,unit:'%',lo:-10,hi:10,min:-25,max:25,fine:'The engine barely has to correct its fuel. Nothing to do.'},
 {id:'battery',name:'Battery',read:'Resting voltage',val:12.6,unit:' V',lo:12.4,hi:12.9,min:11.4,max:13.2,fine:'Holding its charge overnight. Nothing to do.'},
 {id:'cooling',name:'Radiator',read:'Coolant temperature',val:91,unit:' °C',lo:80,hi:105,min:40,max:130,fine:'Warms up and settles as it should. Nothing to do.'},
 {id:'engine',name:'Engine',read:'Misfires on the last trip',val:0,unit:'',lo:0,hi:2,min:0,max:20,fine:'All four cylinders are firing. Nothing to do.'},
 {id:'cat',name:'Exhaust',read:'Rear oxygen sensor',val:.66,unit:' V',lo:.5,hi:.8,min:0,max:1,fine:'The exhaust is being cleaned properly. Nothing to do.'}];
const FAULTS={
 air:{part:'hose',val:10.6,short:'Air hose leaking',title:'Leaking air hose',cause:'Air leak',code:'P0171',rank:3,when:'this week',act:'Hold a slot',
  why:'Extra air is slipping in, so the engine keeps adding fuel to make up for it.',todo:'Ask the garage to check the hose between the air filter and the engine for a split or a loose clamp.',
  en:'has a leaking air hose. The engine is adding about 8% more fuel than this cab normally needs. Get it checked this week.',hi:'की एयर होज़ लीक कर रही है। इंजन इस गाड़ी के सामान्य से लगभग 8% ज़्यादा फ़्यूल डाल रहा है। इसी हफ़्ते गैराज में दिखा लें।'},
 battery:{part:'battery',val:11.9,short:'Battery slow to recover',title:'Weak battery',cause:'Weak battery',code:'P0562',rank:2,when:'this week',act:'Hold a slot',
  why:'It rested below 12.2 volts on three mornings in a row, so one cold start may not work.',todo:'Ask the garage to test the battery, and the alternator that charges it.',
  en:'has a weak battery. It rested below 12.2 volts three mornings in a row. Test it this week, before it fails to start.',hi:'की बैटरी कमज़ोर है। लगातार तीन सुबह वोल्टेज 12.2 से नीचे रहा। गाड़ी बंद पड़ने से पहले इसी हफ़्ते जाँच करा लें।'},
 heat:{part:'cooling',val:113,short:'Engine running too hot',title:'Overheating',cause:'Overheating',code:'P0217',rank:5,when:'today',act:'Hold a slot',
  why:'The coolant passed 105 °C and stayed there. Driving on can warp the engine.',todo:'Stop and let it cool for 30 minutes. Then have the coolant level, the fan and the hoses checked before the next trip.',
  en:'is overheating. Ask the driver to stop somewhere safe and let it cool. Don’t open the radiator cap while it’s hot.',hi:'का इंजन बहुत गर्म हो रहा है। ड्राइवर से कहें कि सुरक्षित जगह रोककर ठंडा होने दें। गर्म हालत में रेडिएटर का ढक्कन न खोलें।'},
 service:{part:'',short:'Service due in 400 km',title:'Service due',cause:'Service',code:'',rank:1,when:'this month',act:'Hold a slot',why:'It has done 9,600 km since the last one.',todo:'Oil, oil filter and a general check.',en:'needs a service in about 400 km.',hi:'की सर्विस लगभग 400 किमी में होनी है।'}};
const CABS=[
 {id:'RJ 15 AB 1234',car:'Swift',year:2022,driver:'Ramesh',odo:48321,fault:'air',kml:17.8,skill:.82,fuel:68},
 {id:'HR 55 T 4821',car:'Dzire',year:2021,driver:'Sunil',odo:61240,fault:'battery',kml:18.6,skill:.70,fuel:41},
 {id:'DL 1Z C 7306',car:'WagonR',year:2020,driver:'Imran',odo:79900,fault:'service',kml:19.4,skill:.88,fuel:77},
 {id:'DL 3C AB 5678',car:'Innova',year:2021,driver:'Harpreet',odo:32100,fault:'',kml:12.4,skill:.93,fuel:91},
 {id:'UP 16 DT 2290',car:'Ertiga',year:2023,driver:'Dinesh',odo:27460,fault:'',kml:16.9,skill:.58,fuel:55},
 {id:'HR 38 X 9054',car:'Camry',year:2022,driver:'Vikas',odo:39015,fault:'',kml:16.1,skill:.85,fuel:62}];
// Which 3D car stands in for each cab. Guessed from the name unless someone has chosen.
const SHAPES={taxi:'Taxi',small:'Small car',suv:'SUV',luxury:'Luxury'};
const guessShape=n=>/innova|ertiga|creta|xuv|scorpio|fortuner|brezza|nexon|venue|seltos|carens|bolero|harrier|safari|punch|suv/i.test(n)?'suv':/camry|merc|benz|audi|bmw|lexus|volvo|jaguar|superb|s-?class|e-?class|luxury/i.test(n)?'luxury':/wagon|alto|i10|kwid|celerio|s-?presso|tiago|baleno|ignis|santro|eon/i.test(n)?'small':'taxi';
const shapeOf=c=>SHAPES[c.shape]?c.shape:guessShape(c.car||'');
// Sample places and emergency contacts. The numbers are masked because they aren't real people.
const PLACES={'RJ 15 AB 1234':'Kotputli on NH 48','HR 55 T 4821':'IFFCO Chowk, Gurugram','DL 1Z C 7306':'Dhaula Kuan, Delhi','DL 3C AB 5678':'Kashmere Gate, Delhi','UP 16 DT 2290':'Sector 62, Noida','HR 38 X 9054':'Badarpur, Faridabad'};
const HELP={'RJ 15 AB 1234':[{n:'Sunita',r:'Wife',p:'98••• ••417'}],'HR 55 T 4821':[{n:'Kavita',r:'Wife',p:'99••• ••052'}],'DL 1Z C 7306':[{n:'Salma',r:'Mother',p:'97••• ••338'}],'DL 3C AB 5678':[{n:'Gurpreet',r:'Brother',p:'98••• ••906'}],'UP 16 DT 2290':[{n:'Rekha',r:'Wife',p:'95••• ••271'}],'HR 38 X 9054':[{n:'Anil',r:'Brother',p:'96••• ••640'}]};
// What can be bought. The monthly fee is the same for all three.
const FEE=250,OWN={p:7499,y:999},KITS={lite:{n:'Plug',p:3000,d:'Early warnings, the fleet board and crash messages.'},screen:{n:'Plug with screen',p:4200,d:'The same plug, and a screen so the driver sees every alert.'},pro:{n:'Pro',p:5999,d:'Everything included: the plug, a dashcam, one shared screen, crash messages and video proof for claims.'}};
const KIT0={'RJ 15 AB 1234':'pro','HR 55 T 4821':'screen','HR 38 X 9054':'screen'}; // sample cabs with more than the plug
const WAIT=15; // seconds the driver has to say they're okay
const ROUTES=[['Pilani to Jaipur',210],['Jaipur to Delhi',268],['Delhi to Pilani',223],['Airport run, Delhi',41],['Gurugram to Noida',52],['Jaipur city',34],['Delhi to Agra',233],['Noida city',28],['Pilani to Jhunjhunu',48],['Delhi to Rohtak',74]];
const GARAGES=['Verma Auto Works','QuickFix Garage','City Motors'];
const WEAR=[['Engine oil',10000,.88],['Air filter',15000,.79],['Spark plugs',30000,.72],['Timing belt',90000,.55]];
const PAPERS=[['Registration certificate','RC',9.2],['Commercial permit','Permit',1.4],['Fitness certificate','Fitness',.62],['Insurance policy','Insurance',.31],['Pollution certificate','PUC',.07]];
const FIELDS={score:['Driving score','How smoothly the cab is driven. Never shows where it went.'],faults:['Faults','Current faults, and whether they were repaired.'],odo:['Distance driven','The odometer reading, once a day.'],trips:['Trip history','Shows where the cab goes, and when. The most private of the four.']};
const PEOPLE=[
 {n:'Priya Mehta',id:'RJ 14 CK 7781',car:'Baleno',score:71,codes:1,odo:36210,night:12,share:['score','faults']},
 {n:'Amit Kumar',id:'DL 8C AX 0923',car:'City',score:91,codes:0,odo:22480,night:4,share:['score','faults','odo']},
 {n:'Sunita Rao',id:'HR 26 DQ 5517',car:'Creta',score:48,codes:3,odo:58820,night:41,share:['score','faults','odo','trips']},
 {n:'Meena Kapoor',id:'UP 32 KL 6640',car:'Tiago',score:78,codes:0,odo:18900,night:8,share:[]},
 {n:'Ajay Verma',id:'RJ 45 CB 3108',car:'Nexon',score:88,codes:0,odo:41200,night:15,share:['score']},
 {n:'Deepa Nair',id:'DL 5S BT 4412',car:'i20',score:64,codes:1,odo:50370,night:34,share:[],shy:1}];

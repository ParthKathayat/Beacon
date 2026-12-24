// Real data: car 130 of the Vehicle Energy Dataset (Ann Arbor, US, 2017-18). Long-term fuel trim, one value per trip, and the day of the study.
const TRIPS=[4.7,3.1,7,7.8,7.8,7.8,8.6,7,8.6,8.6,6.2,4.7,4.7,4.7,8.6,4.7,8.6,7,10.9,10.9,12.5,10.2,11.7,12.5,11.7,10.9,10.9,8.6,10.2,8.6,10.9,9.4,10.2,12.5,12.5,10.9,13.3,10.9,15.6,15.6,11.7,15.6,13.3,13.3,11.7,15.6,17.2,21.9,20.3,18,6.2,12.5];
const DAYS=[13,13,16,17,17,17,17,19,20,20,21,22,22,23,27,28,28,96,96,97,97,99,103,104,108,109,109,109,179,180,182,183,201,211,236,237,240,241,253,256,258,258,262,311,366,367,369,369,369,369,373,374];
// Real data: typical fuel trim (absolute, percent) of the 151 petrol cars, sorted.
const CARS=[.4,.8,.8,1.2,1.2,1.2,...Array(9).fill(1.6),2,2,2,2.1,...Array(15).fill(2.3),...Array(6).fill(2.7),...Array(13).fill(3.1),...Array(9).fill(3.5),...Array(9).fill(3.9),...Array(8).fill(4.3),...Array(11).fill(4.7),5.1,5.1,5.1,5.5,5.5,5.5,5.5,5.9,6.1,...Array(7).fill(6.2),...Array(6).fill(6.6),7,7,7,7,7.4,7.4,7.4,7.4,...Array(7).fill(7.8),...Array(5).fill(8.2),8.6,9.4,9.4,9.4,9.8,10.2,10.2,10.9,11.3,11.3,11.3,11.7,12.5,14.1,15.2,15.6,16.8,21.1,22.3];
const TEAM=['Atharv Kulshrestha','Parth Kathayat','Ansh Kewalramani','Prachita Pande','Atharva Tomar','Hardik Jasuja'];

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
  en:'has a leaking air hose. The engine has been adding extra fuel on 6 of the last 10 trips. Get it checked this week.',hi:'की एयर होज़ लीक कर रही है। पिछली 10 में से 6 ट्रिप में इंजन ने ज़्यादा फ़्यूल डाला है। इसी हफ़्ते गैराज में दिखा लें।'},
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
 {id:'HR 38 X 9054',car:'Aura',year:2022,driver:'Vikas',odo:39015,fault:'',kml:18.1,skill:.85,fuel:62}];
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

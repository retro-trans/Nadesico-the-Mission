import unittest
import build,script,struct,json,zipfile
from pathlib import Path
class BuildTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.trans={}
        for p in (script.work/'translation/en').glob('*.en.json'):
            cls.trans.update(json.loads(p.read_text('utf8')))
        cls.rows=script.extract(script.source)
        cls.rebuilt=build.scripts(cls.trans)
    def test_base(self):
        self.assertEqual(build.scripts({}),script.source)
        build.verify(self.rebuilt,self.trans)
    def test_inline_speaker(self):
        import scenes
        cast=scenes.voices(self.rows)
        for key in ('0A57','0A88','0B5D','0BD5','0C73','0CE2'):
            self.assertEqual(cast['023-'+key],{self.rows['023-0A4A']['jp']})
        self.assertEqual(cast['023-0BA1'],{self.rows['023-21E4']['jp']})
    def test_static_script_coverage(self):
        runtime={k for k,r in self.rows.items() if r['jp']=='{sigma}'}
        self.assertEqual(len(runtime),121)
        self.assertEqual(len(self.rows),11699)
        self.assertEqual(set(self.trans),self.rows.keys()-runtime)
        for k,r in self.rows.items():
            if k in runtime:
                self.assertEqual({ref[1] for ref in r['refs']},{'10A3'})
            else:
                self.assertTrue(self.trans[k]['en'].strip(),k)
                self.assertTrue(self.trans[k]['en'].isascii(),k)
    def test_nagumo_profile(self):
        events=json.loads((script.work/'translation/en/events.json').read_text('utf8'))
        terms=json.loads((script.work/'glossary/terms.json').read_text('utf8'))
        profile=events['CH01/EDW04']
        dialog=self.trans['007-053C']['en'].replace('{br6}',' ')
        self.assertIn(profile[0][0],dialog)
        self.assertIn('中佐',self.rows['007-053C']['jp'])
        self.assertEqual(terms['中佐'],'Commander')
        self.assertIn('Joint Forces Cdr.',dialog)
        self.assertEqual(profile[-1][0],'Cdr., Joint Forces 2nd Fleet')
    def test_skill_prompts(self):
        def value(off):
            return self.trans['134-'+off]['en']
        for menu,learn,rank in [
            ('2236','229D','22E6'),('2241','234D','2364'),('224A','2336',None),
            ('2383','23E9','2402'),('238E','239E',None),('2395','23B3','23CA'),
            ('2438','2459',None),('2441','2470','2489'),('244C','24AA',None),
            ('24C5','24DC',None),('24CC','24F1',None),('24D3','2506','251D')]:
            self.assertIn(value(menu),value(learn))
            if rank:self.assertIn(value(menu),value(rank))
    def test_stage_labels(self):
        edits={}
        for stage in range(1,8):
            key=f'000-{2108+11*(stage-1):04X}'
            row=self.rows[key]
            self.assertEqual([r[1] for r in row['refs']],['2013','201B'])
            edits[key]=dict(sha=row['sha'],en=f'Stage {stage}')
        data=build.scripts(edits)
        for key,v in edits.items():
            pointers=[struct.unpack_from('<H',data,r[0])[0] for r in self.rows[key]['refs']]
            self.assertEqual(pointers[0],pointers[1])
            self.assertNotEqual(pointers[0],int(key[4:],16))
            pos=6+struct.unpack_from('<H',data)[0]+pointers[0]
            self.assertEqual(data[pos:].split(b'\0',1)[0],build.english(v['en']))
    def test_borrowed_aestivalis(self):
        # Identical Japanese has a different implied subject on Jun's route.
        for first,second in [('094-0478','118-04F7'),('095-002F','119-002F')]:
            self.assertEqual(self.rows[first]['jp'],self.rows[second]['jp'])
            self.assertRegex(self.trans[first]['en'].lower(),r'\bshe\b')
            self.assertRegex(self.trans[second]['en'].lower(),r'\bhe\b')
    def test_name_grid(self):
        import keyboard,font,string
        keys=keyboard.grid()
        self.assertTrue(set(string.ascii_letters+string.digits)<=set(keys))
        self.assertEqual(len(set(keys.replace(' ',''))),85)
        changes=font.patch()
        for i,c in enumerate(keys):
            actual=struct.unpack_from('<I',changes[font.EXE],keyboard.TABLE+4*i)[0]
            self.assertEqual(actual,0x8140 if c==' ' else int.from_bytes(build.english(c),'big'))
        self.assertLessEqual(6*max(font.font(24)[0]),144)
        self.assertLessEqual(len(changes['/NADE24.FON']),2048*(font.LOC['/NADE16.FON']-font.LOC['/NADE24.FON']))
    def test_vwf_glyphs(self):
        """Read the hook literals, advances and packed glyphs just as the disc stores them."""
        import font
        changes=font.patch()
        exe=changes[font.EXE]
        table=changes[font.TBL]
        hook=struct.unpack_from('<I',exe,0x71f98)[0]-font.BASE
        first,large,small=struct.unpack_from('<III',exe,hook+32)
        self.assertEqual(first,0x8540)
        for size,address in ((24,large),(16,small)):
            advances=exe[address-font.BASE:address-font.BASE+96]
            self.assertEqual(len(advances),96)
            self.assertLess(advances[font.code('i')-64],advances[font.code('W')-64])
            packed=changes[f'/NADE{size}.FON']
            self.assertEqual(len(packed),1519*size*size//2)
            for i in range(94):
                char=chr(32+i)
                sjis=int.from_bytes(build.english(char),'big')
                self.assertTrue(first<=sjis<first+96)
                self.assertNotEqual(sjis,0x857f)
                key=struct.unpack_from('<H',exe,font.MAP+2*(sjis-0x8100))[0]-256
                index=struct.unpack_from('<H',table,2*key)[0]
                self.assertEqual(index,1421+i)
                cell=size*size//2
                raw=packed[index*cell:(index+1)*cell]
                ink=[j%size for j in range(size*size)
                     if (raw[j//2]>>(0 if j%2 else 4))&15]
                self.assertEqual(bool(ink),char!=' ',char)
                advance=advances[sjis-first]
                self.assertTrue(0<advance<=size,char)
                self.assertLess(max(ink,default=-1),advance-1,char)
    def test_awards(self):
        import collections
        items=json.loads((script.work/'glossary/items.json').read_text('utf8'))
        names=collections.Counter()
        for k,r in self.rows.items():
            if not r['jp'].endswith('入手しました'):continue
            name,tail=r['jp'][1:].split('』',1)
            names[name]+=1
            en=self.trans[k]['en']
            self.assertIn(items[name],en,k)
            self.assertEqual('２つ' in tail,en.startswith('Two '),k)
            self.assertEqual('３つ' in tail,en.startswith('Three '),k)
            self.assertTrue(en.endswith('acquired.'),k)
        self.assertEqual((len(names),sum(names.values())),(44,170))
    def test_item_substitution(self):
        import font
        tr=json.loads((script.work/'translation/en/exe/alerts.en.json').read_text('utf8'))
        widths=font.font(24)[0]
        for k,v in tr.items():
            if not 0x80c44<=int(k[3:],16)<=0x80e98:continue
            s=tr['EX-080C24']['en']%v['en']
            self.assertLessEqual(len(build.english(s))+1,128,k)
            for line in s.split('{br0}'):
                self.assertLessEqual(sum(widths[font.code(c)-64] for c in line),456,k)
    def test_stale(self):
        with self.assertRaises(AssertionError):
            build.scripts({'001-001A':dict(self.trans['001-001A'],sha='stale')})
    def test_control_loss(self):
        with self.assertRaises(AssertionError):
            build.scripts({'001-001A':dict(self.trans['001-001A'],en='Welcome')})
    def test_overflow(self):
        with self.assertRaises(ValueError):
            build.scripts({'001-00D7':dict(self.trans['001-00D7'],en='WWWW'*40)})
    def test_pointer(self):
        bad=self.rebuilt.copy()
        p=self.rows['001-001A']['refs'][0][0]+script.SIZE
        struct.pack_into('<H',bad,p,65535)
        with self.assertRaises(AssertionError):build.verify(bad,self.trans)
    def test_unrelated(self):
        bad=self.rebuilt.copy()
        bad[script.SIZE+8]^=1
        with self.assertRaises(AssertionError):build.verify(bad,self.trans)
    def test_proficiency_capacity(self):
        import resident,font
        tr=json.loads((script.work/'translation/en/exe/alerts.en.json').read_text('utf8'))
        self.assertEqual(tr['EX-0859DC']['en'],'Pts')
        tr['EX-0859DC']['en']='Points'
        with self.assertRaisesRegex(AssertionError,'proficiency tally'):
            resident.patch(font.patch(),build.english,tr)
    def test_pilot_tutorials(self):
        en=script.work/'translation/en'
        alerts=json.loads((en/'exe/alerts.en.json').read_text('utf8'))
        growth=alerts['EX-083744']['en']
        self.assertEqual(growth.split('{br0}')[0],'Growth types')
        self.assertLessEqual(len(build.english(growth))+1,128)
        scenes=json.loads((en/'scenes.en.json').read_text('utf8'))
        example=scenes['010-2A5F']['en']
        self.assertIn('Missiles use Projectile',example)
        self.assertIn('Punches use Impact',example)

    def test_repair_messages(self):
        import resident,font
        tr=json.loads((script.work/'translation/en/exe/alerts.en.json').read_text('utf8'))
        widths=font.font(24)[0]
        for part in resident.REPAIR_PARTS:
            component=tr['EX-'+part]['en']
            self.assertTrue(component.isascii() and component.strip())
            for key in ('EX-08CF94','EX-08CFC8'):
                message=tr[key]['en']
                self.assertEqual(message.count('{star}'),1)
                expanded=message.replace('{star}',component)
                self.assertLessEqual(len(build.english(expanded))+1,128,(key,component))
                for line in expanded.split('{br0}'):
                    self.assertLessEqual(sum(widths[font.code(c)-64] for c in line),456,(key,component))
    def test_alert_token(self):
        import resident,font
        tr=json.loads((script.work/'translation/en/exe/alerts.en.json').read_text('utf8'))
        tr['EX-082FEC']['en']='%s{br0}hit{br0}hard'
        with self.assertRaisesRegex(AssertionError,'082FEC'):
            resident.patch(font.patch(),build.english,tr)
    def test_help_panels(self):
        import font,resident
        original=script.get(font.EXE)
        rows=build.executable.inventory()
        tr=json.loads((script.work/'translation/en/exe/alerts.en.json').read_text('utf8'))
        skills=json.loads((script.work/'glossary/skills.json').read_text('utf8'))
        self.assertEqual({int(v['description_table'],16) for v in skills.values()},
                         set(range(0xe7d74,0xe7e04,12)))
        for v in skills.values():
            self.assertEqual(self.trans[v['menu']]['en'],v['en'])
        changes=font.patch()
        start=len(changes[resident.FONT])
        resident.patch(changes,build.english,tr)
        data=changes[resident.FONT]
        mapped={}
        for addr,off in struct.iter_unpack('<II',data[start:start+8*sum(len(rows[k]['refs']) for k in tr)]):
            mapped[addr-font.BASE]=off
        widths=font.font(16)[0]
        used=[]
        for base,count in [(0xe75d8,10),(0xe7898,21),(0xe7d74,12)]:
            for loc in range(base,base+count*12,4):
                offset=struct.unpack_from('<I',original,loc)[0]-font.BASE
                if offset==0x917d8:
                    self.assertNotIn(loc,mapped)
                    continue
                key=f'EX-{offset:06X}'
                used.append(key)
                line=tr[key]['en']
                self.assertLessEqual(sum(widths[font.code(c)-64] for c in line),240,key)
                self.assertEqual(data[mapped[loc]:].split(b'\0',1)[0],build.english(line),key)
        self.assertEqual((len(used),len(set(used))),(120,110))
        used=[]
        for loc in range(0xe6c58,0xe7144,4):
            offset=struct.unpack_from('<I',original,loc)[0]-font.BASE
            if offset==0x8e91c:
                self.assertNotIn(loc,mapped)
                continue
            key=f'EX-{offset:06X}'
            used.append(key)
            line=tr[key]['en']
            self.assertLessEqual(sum(widths[font.code(c)-64] for c in line),240,key)
            self.assertEqual(data[mapped[loc]:].split(b'\0',1)[0],build.english(line),key)
        self.assertEqual((len(used),len(set(used))),(287,269))
    def test_aliases_and_vmu(self):
        import font,resident
        original=script.get(font.EXE)
        changes=font.patch()
        b=changes[font.EXE]
        build.executable.patch(b,build.english)
        tr=json.loads((script.work/'translation/en/exe/alerts.en.json').read_text('utf8'))
        resident.patch(changes,build.english,tr)
        refs={p for k,v in build.executable.inventory().items() if k in tr for p in v['refs']}
        for start,step,count in [(0xce808,168,81),(0xd2dc8,64,17),(0xe1640,132,93)]:
            for i in range(count):
                loc=start+step*i+4
                self.assertNotIn(loc,refs)
                self.assertEqual(b[loc:loc+4],original[loc:loc+4])
                off=struct.unpack_from('<I',b,loc)[0]-font.BASE
                if off>=0:
                    end=original.index(0,off)+1
                    self.assertEqual(b[off:end],original[off:end])
        self.assertEqual(b[0x8d3dc:0x8d400],b'Nadesico'.ljust(16,b'\0')+b'Nadesico Mission'+bytes(4))
    def test_resident_table(self):
        import resident,font
        tr=json.loads((script.work/'translation/en/exe/alerts.en.json').read_text('utf8'))
        changes=font.patch()
        original=bytes(changes[resident.FONT])
        resident.patch(changes,build.english,tr)
        data=changes[resident.FONT]
        self.assertEqual(data[:len(original)],original)
        b=changes[font.EXE]
        self.assertEqual(struct.unpack_from('<I',b,resident.CALL)[0],font.BASE+resident.HOOK)
        self.assertEqual(struct.unpack_from('<I',b,resident.HOOK+36)[0],len(original))
        rows=build.executable.inventory()
        dest={font.BASE+p:k for k in tr for p in rows[k]['refs']}
        for i in range(len(dest)):
            addr,off=struct.unpack_from('<II',data,len(original)+8*i)
            k=dest.pop(addr)
            self.assertEqual(off%2,0)
            self.assertLess(off,len(data))
            self.assertEqual(struct.unpack_from('<I',b,addr-font.BASE)[0],font.BASE+int(k[3:],16))
            self.assertIn(0,data[off:off+128])
        self.assertFalse(dest)
        self.assertEqual(data[len(original)+8*(i+1):][:4],bytes(4))
    def test_disc(self):
        import font,interface,resident
        expected=font.patch()
        expected.update(interface.disc_changes())
        import movies
        expected.update(movies.resources())
        from audit import entries
        cat=expected['/WEAPON.CAT']
        before=script.get('/WEAPON.CAT')
        self.assertEqual(len(list(entries(cat))),12)
        _,pos,tile=next(e for e in entries(before) if e[0]=='BUKI11.PVR')
        self.assertEqual(cat[:pos],before[:pos])
        self.assertEqual(cat[pos+len(tile):],before[pos+len(tile):])
        self.assertNotEqual(cat[pos:pos+len(tile)],tile)
        build.executable.patch(expected[font.EXE],build.english)
        alerts=json.loads((script.work/'translation/en/exe/alerts.en.json').read_text('utf8'))
        resident.patch(expected,build.english,alerts)
        expected[script.DAT]=self.rebuilt
        with zipfile.ZipFile(build.out/f'Nadesico-English-{build.version}.dcp') as z:
            self.assertCountEqual(z.namelist(),[k[1:]+'.xdelta' for k in expected])
        image=build.out/'English-track03.iso'
        with image.open('rb') as stream:
            for path,data in expected.items():
                lba=font.LOC.get(path,script.files[path][0])
                stream.seek((lba-45000)*2048)
                self.assertTrue(stream.read(len(data))==data,path)
    def test_full_names(self):
        lba,size=struct.unpack_from('<I4xI',script.read(45016,2048),158)
        data=script.read(lba,size)
        entries=script.directory_index(data)
        self.assertNotEqual(entries['BC.PVR'],entries['BBC.PVR'])
        self.assertEqual({n:struct.unpack_from('<I4xI',data,i+2) for n,i in entries.items()},
                         {n[1:]:v for n,v in script.files.items() if n.count('/')==1})
    def test_tiles(self):
        import interface,pvr
        layouts=json.loads((script.work/'ui/tiles.json').read_text('utf8'))
        for name,(data,boxes) in interface.resources().items():
            self.assertEqual(boxes,layouts[name])
            original=interface.source_tile(name)
            if name in ('BB','BC'):
                panel=pvr.unpack(data)[2]
                # Include the shadow in the margin check.
                self.assertTrue((panel[186:207,284:293]==panel[186:207,303:304]).all(),name)
                self.assertTrue((panel[186:207,210:284]==0xaf7c).any(),name)
            self.assertEqual(data[:32],original[:32])
            changed=pvr.unpack(data)[2]!=pvr.unpack(original)[2]
            for t in boxes:
                x,y,w,h=[t[k] for k in ('x','y','w','h')]
                box=changed[y:y+h,x:x+w]
                self.assertEqual(box.shape,(h,w))
                if t['text'].strip():self.assertTrue(box.any(),(name,t))
                box[:]=False
            self.assertFalse(changed.any(),name)
    def test_stage_maps(self):
        import stages
        layouts = list(stages.layouts())
        self.assertEqual(len(layouts), 10)
        with (build.out/'English-track03.iso').open('rb') as disc:
            for layout in layouts:
                name = layout[0]
                for extension in ('.DAT', '.PVR'):
                    path = name + extension
                    lba, size = script.files[path]
                    disc.seek((lba-45000)*2048)
                    data = disc.read(size)
                    original = script.get(path)
                    if extension == '.DAT' or name[-2:] in ('04','05','09'):
                        self.assertTrue(data == original, path)
                    else:
                        self.assertFalse(stages.assemble(layout, data).tobytes() ==
                                         stages.assemble(layout, original).tobytes(), path)
    def test_movie_inventory(self):
        import movies,hashlib
        inventory=json.loads((script.root/'docs/movie-status.json').read_text('utf8'))
        speech=json.loads((script.work/'translation/en/speech.json').read_text('utf8'))
        self.assertEqual(set(inventory),{k for k in script.files if k.endswith('.SFD')})
        labels=movies.labels()
        self.assertEqual(set(labels),{k[1:-4] for k,v in inventory.items() if v['edited']})
        for path,record in inventory.items():
            raw=script.get(path)
            self.assertEqual(record['sha256'],hashlib.sha256(raw).hexdigest(),path)
            self.assertEqual(record['cues'],[f'{Path(path).stem}-{a:04}' for a,b,*_ in speech.get(path[1:-4],[])])
            stream=b''.join(raw[a:b] for a,b,_ in movies.spans(raw))
            self.assertEqual(record['frames'],len(movies.frames(stream)),path)
    def test_movie_packets(self):
        import movies,io,subtitles,navigation
        import numpy as np
        rows=movies.labels()
        speech=subtitles.add_speech({})
        with (build.out/'English-track03.iso').open('rb') as disc:
            for name,labels in rows.items():
                path='/'+name+'.SFD'
                old=script.get(path)
                disc.seek((script.files[path][0]-45000)*2048)
                new=disc.read(len(old))
                self.assertNotEqual(old,new)
                prev=0
                for start,end,_ in movies.spans(old):
                    self.assertTrue(old[prev:start]==new[prev:start],path)
                    prev=end
                self.assertTrue(old[prev:]==new[prev:],path)
                def positions(data):
                    v=b''.join(data[a:b] for a,b,t in movies.spans(data))
                    return [(p,int.from_bytes(v[p+4:p+6],'big')>>3) for p in movies.frames(v)]
                info=positions(old)
                self.assertEqual(info,positions(new))
                samples={}
                for a,b,x,y,w,h,line in speech.get(name,[]):
                    ref=np.asarray(movies.lettering(line,w,h).convert('L'),dtype=float)
                    for number in {a,(a+b)//2,b-1}:
                        samples.setdefault(number,[]).append((x,y,w,h,line,ref))
                if name in ('CH04/AN_07','CH04/AN_11B','CH04/AN_11C'):
                    tracks=navigation.fleet() if name.endswith('07') else navigation.chart(name[-1])
                    if name.endswith(('11B','11C')):
                        # Detect exposed cyan lettering during the two solar-system
                        # pans. Exclude the planets below the moving legends.
                        first=752 if name.endswith('11B') else 750
                        with movies.av.open(io.BytesIO(old),format='mpeg') as native:
                            for n,source in enumerate(native.decode(video=0)):
                                if n<first:continue
                                if n>=first+62:break
                                bottom=83 if n<first+52 else 93
                                rgb=source.to_ndarray(format='rgb24')[:bottom].astype('int16')
                                r,g,b=rgb.transpose(2,0,1)
                                exposed=(b>140)&(g>145)&(r>80)&(g+10>=r)&(b+10>=r)
                                for a,b,x,y,w,h,_ in tracks:
                                    if a<=n<b:exposed[y:y+h,x:x+w]=False
                                # A few highlights on Omoikane and the orbit
                                # pointers share the same colour.
                                self.assertLessEqual(int(exposed.sum()),4,(name,n))
                    for a,b,x,y,w,h,line in tracks:
                        self.assertIn([a,b,x,y,w,h,line],labels)
                        if not line.strip():continue
                        ref=np.asarray(movies.lettering(line,w,h).convert('L'),dtype=float)
                        ink=np.where(ref>120)[1]+x
                        self.assertGreaterEqual(ink.min(),10,(name,a,line))
                        self.assertLess(ink.max(),310,(name,a,line))
                        for number in range(a,b):
                            samples.setdefault(number,[]).append((x,y,w,h,line,ref))
                with movies.av.open(io.BytesIO(new),format='mpeg') as src:
                    count=0
                    for frame in src.decode(video=0):
                        self.assertFalse(frame.is_corrupt,(path,count))
                        if count in samples:
                            plane=frame.to_ndarray(format='yuv420p')[:frame.height]
                            for x,y,w,h,line,ref in samples.pop(count):
                                tile=plane[y:y+h,x:x+w]
                                contrast=tile[ref>170].mean()-tile[ref<50].mean()
                                self.assertGreater(contrast,90,(path,count,line,contrast))
                        if name=='CH03/AN_05' and count in (488,489):
                            self.assertLess(frame.to_ndarray(format='gray').mean(),5)
                        count+=1
                    self.assertFalse(samples.keys())
                    self.assertEqual(count,len(info))
                    for start,end,x,y,w,h,text in labels or []:
                        self.assertTrue(0<=start<end<=count and 0<=x<x+w<=frame.width and 0<=y<y+h<=frame.height and text)
    def test_patch(self):
        import tempfile,pyxdelta
        archive=build.out/f'Nadesico-English-{build.version}.dcp'
        with zipfile.ZipFile(archive) as z,tempfile.TemporaryDirectory(dir=script.work) as td,(build.out/'English-track03.iso').open('rb') as fp:
            folder=Path(td)
            lba,size=struct.unpack_from('<I4xI',script.read(45016,2048),158)
            fp.seek((lba-45000)*2048)
            root=fp.read(size)
            self.assertTrue(z.namelist())
            for n in z.namelist():
                self.assertFalse(Path(n).is_absolute() or '..' in Path(n).parts or '\\' in n)
                f=n.removesuffix('.xdelta')
                self.assertIn('/'+f,script.files)
                original=folder/'clean'
                original.write_bytes(script.get('/'+f))
                out=folder/'decoded'
                if out.exists():out.unlink()
                self.assertTrue(pyxdelta.decode(str(original),z.extract(n,td),str(out)),f)
                parent,_,base=('/'+f).rpartition('/')
                table=root
                if parent:
                    sector,length=script.directories[parent]
                    fp.seek((sector-45000)*2048)
                    table=fp.read(length)
                i=script.directory_index(table)[base]
                start,count=struct.unpack_from('<I4xI',table,i+2)
                self.assertEqual((start,count),(struct.unpack_from('>I',table,i+6)[0],struct.unpack_from('>I',table,i+14)[0]))
                fp.seek((start-45000)*2048)
                self.assertTrue(fp.read(count)==out.read_bytes(),f)
if __name__=='__main__':unittest.main()

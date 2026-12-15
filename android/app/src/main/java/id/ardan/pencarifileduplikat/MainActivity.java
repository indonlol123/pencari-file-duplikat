package id.ardan.pencarifileduplikat;
import android.app.*;
import android.content.*;
import android.graphics.Color;
import android.net.Uri;
import android.os.*;
import android.provider.OpenableColumns;
import android.widget.*;
import java.io.*;
import java.security.MessageDigest;
import java.util.*;

public class MainActivity extends Activity {
    Ui ui; LinearLayout content; List<Uri> files=new ArrayList<>(); String report=""; boolean busy;
    protected void onCreate(Bundle b){super.onCreate(b);ui=new Ui(this,Color.rgb(15,118,110));
      getWindow().setStatusBarColor(ui.bg);getWindow().setNavigationBarColor(ui.bg);render();}
    void render(){content=ui.column();ui.header(content,"⧉","File Duplikat","Bandingkan isi berkas, bukan hanya nama");
      ui.summary(content,"Berkas dipilih",files.size()+"",files.isEmpty()?"Pilih minimal dua berkas":"Siap diperiksa");
      Button pick=ui.primary("Pilih berkas");pick.setOnClickListener(v->pick());ui.add(content,pick);
      if(!files.isEmpty()){Button scan=ui.secondary(busy?"Memeriksa...":"Periksa duplikat");scan.setEnabled(!busy);
        scan.setOnClickListener(v->scan());ui.add(content,scan,10);}
      if(!report.isEmpty()){ui.space(content,20);ui.section(content,"Hasil",null,null);
        LinearLayout card=ui.card();TextView t=ui.text(report,14,ui.ink,false);t.setTypeface(android.graphics.Typeface.MONOSPACE);card.addView(t);ui.add(content,card);}
      TextView note=ui.text("Aplikasi ini hanya membaca berkas. Tidak ada berkas yang dihapus.",12,ui.muted,false);ui.add(content,note,16);
      setContentView(ui.screen(content,null));}
    void pick(){Intent i=new Intent(Intent.ACTION_OPEN_DOCUMENT);i.addCategory(Intent.CATEGORY_OPENABLE);i.setType("*/*");
      i.putExtra(Intent.EXTRA_ALLOW_MULTIPLE,true);startActivityForResult(i,1);}
    protected void onActivityResult(int req,int res,Intent data){super.onActivityResult(req,res,data);
      if(req!=1||res!=RESULT_OK||data==null)return;files.clear();report="";
      if(data.getClipData()!=null)for(int i=0;i<data.getClipData().getItemCount();i++)files.add(data.getClipData().getItemAt(i).getUri());
      else if(data.getData()!=null)files.add(data.getData());render();}
    void scan(){busy=true;report="";render();new Thread(()->{Map<String,List<String[]>> groups=new LinkedHashMap<>();long wasted=0;int dup=0;
      for(Uri uri:files){String[] meta=meta(uri);try{String hash=hash(uri);
        groups.computeIfAbsent(hash,k->new ArrayList<>()).add(new String[]{meta[0],meta[1]});}catch(Exception e){
        groups.computeIfAbsent("gagal-"+uri,k->new ArrayList<>()).add(new String[]{meta[0],"tidak terbaca"});}}
      StringBuilder sb=new StringBuilder();
      for(List<String[]> g:groups.values())if(g.size()>1){dup+=g.size()-1;long size=parse(g.get(0)[1]);wasted+=size*(g.size()-1);
        sb.append(g.size()).append(" berkas sama · ").append(format(size)).append(" per berkas\n");
        for(String[] f:g)sb.append("• ").append(f[0]).append("\n");sb.append("\n");}
      if(dup==0)sb.append("Tidak ditemukan berkas dengan isi yang sama.");
      else sb.insert(0,dup+" salinan duplikat\nRuang yang bisa dihemat: "+format(wasted)+"\n\n");
      report=sb.toString().trim();busy=false;runOnUiThread(this::render);}).start();}
    String[] meta(Uri uri){String name="Berkas",size="0";try(android.database.Cursor c=getContentResolver().query(uri,null,null,null,null)){
      if(c!=null&&c.moveToFirst()){int n=c.getColumnIndex(OpenableColumns.DISPLAY_NAME),s=c.getColumnIndex(OpenableColumns.SIZE);
        if(n>=0)name=c.getString(n);if(s>=0)size=String.valueOf(c.getLong(s));}}catch(Exception ignored){}return new String[]{name,size};}
    String hash(Uri uri)throws Exception{MessageDigest md=MessageDigest.getInstance("SHA-256");
      try(InputStream in=getContentResolver().openInputStream(uri)){byte[] buf=new byte[8192];int n;while((n=in.read(buf))>0)md.update(buf,0,n);}
      StringBuilder sb=new StringBuilder();for(byte x:md.digest())sb.append(String.format("%02x",x));return sb.toString();}
    long parse(String s){try{return Long.parseLong(s);}catch(Exception e){return 0;}}
    String format(long b){if(b<1024)return b+" B";if(b<1048576)return String.format("%.1f KB",b/1024f);return String.format("%.2f MB",b/1048576f);}
}

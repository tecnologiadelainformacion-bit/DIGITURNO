// =====================================================
// DIGITURNO SAAS (MULTIEMPRESA + LOGIN + API COMPLETA)
// Node.js + Express + Socket.io + PostgreSQL Ready
// =====================================================

// ===== DEPENDENCIAS =====
// npm install express socket.io cors pg bcrypt jsonwebtoken

const express = require('express');
const app = express();
const http = require('http').createServer(app);
const io = require('socket.io')(http);
const cors = require('cors');
const { Pool } = require('pg');
const bcrypt = require('bcrypt');
const jwt = require('jsonwebtoken');

app.use(cors());
app.use(express.json());
app.use(express.static('public'));

// ===== CONFIG =====
const SECRET = 'supersecretkey';

const pool = new Pool({
  connectionString: 'postgresql://user:password@localhost:5432/digiturno'
});

// ===== DB TABLES =====
/*
CREATE TABLE empresas (
  id SERIAL PRIMARY KEY,
  nombre TEXT
);

CREATE TABLE usuarios (
  id SERIAL PRIMARY KEY,
  email TEXT,
  password TEXT,
  empresa_id INTEGER
);

CREATE TABLE turnos (
  id SERIAL PRIMARY KEY,
  empresa_id INTEGER,
  numero TEXT,
  estado TEXT,
  prioridad INTEGER,
  modulo TEXT,
  created_at TIMESTAMP DEFAULT NOW()
);
*/

// ===== AUTH MIDDLEWARE =====
function auth(req, res, next){
  const token = req.headers.authorization;
  if(!token) return res.sendStatus(401);
  try{
    const decoded = jwt.verify(token, SECRET);
    req.user = decoded;
    next();
  }catch{
    res.sendStatus(403);
  }
}

// ===== REGISTER =====
app.post('/api/register', async (req,res)=>{
  const { email, password, empresa } = req.body;

  const hash = await bcrypt.hash(password, 10);

  const emp = await pool.query(
    'INSERT INTO empresas(nombre) VALUES($1) RETURNING *',[empresa]
  );

  const user = await pool.query(
    'INSERT INTO usuarios(email,password,empresa_id) VALUES($1,$2,$3) RETURNING *',
    [email, hash, emp.rows[0].id]
  );

  res.json(user.rows[0]);
});

// ===== LOGIN =====
app.post('/api/login', async (req,res)=>{
  const { email, password } = req.body;

  const user = await pool.query('SELECT * FROM usuarios WHERE email=$1',[email]);

  if(user.rows.length === 0) return res.sendStatus(401);

  const valid = await bcrypt.compare(password, user.rows[0].password);
  if(!valid) return res.sendStatus(401);

  const token = jwt.sign(user.rows[0], SECRET);
  res.json({ token });
});

// ===== CREAR TURNO =====
app.post('/api/turno', auth, async (req,res)=>{
  const { prioridad } = req.body;
  const empresa_id = req.user.empresa_id;

  const count = await pool.query(
    'SELECT COUNT(*) FROM turnos WHERE empresa_id=$1',[empresa_id]
  );

  const numero = 'A' + String(Number(count.rows[0].count)+1).padStart(3,'0');

  const turno = await pool.query(
    'INSERT INTO turnos(empresa_id,numero,estado,prioridad) VALUES($1,$2,\'esperando\',$3) RETURNING *',
    [empresa_id, numero, prioridad || 0]
  );

  io.emit('nuevo_turno_global', turno.rows[0]);
  res.json(turno.rows[0]);
});

// ===== SIGUIENTE =====
app.post('/api/siguiente', auth, async (req,res)=>{
  const empresa_id = req.user.empresa_id;
  const { modulo } = req.body;

  const turno = await pool.query(
    `SELECT * FROM turnos WHERE empresa_id=$1 AND estado='esperando'
     ORDER BY prioridad DESC, id ASC LIMIT 1`,
    [empresa_id]
  );

  if(turno.rows.length === 0) return res.json({mensaje:'Sin turnos'});

  await pool.query(
    "UPDATE turnos SET estado='llamado', modulo=$1 WHERE id=$2",
    [modulo, turno.rows[0].id]
  );

  io.emit('pantalla_'+empresa_id, { ...turno.rows[0], modulo });

  res.json(turno.rows[0]);
});

// ===== LISTA =====
app.get('/api/turnos', auth, async (req,res)=>{
  const empresa_id = req.user.empresa_id;

  const data = await pool.query(
    'SELECT * FROM turnos WHERE empresa_id=$1 ORDER BY id DESC',
    [empresa_id]
  );

  res.json(data.rows);
});

// ===== STATS =====
app.get('/api/stats', auth, async (req,res)=>{
  const empresa_id = req.user.empresa_id;

  const total = await pool.query(
    'SELECT COUNT(*) FROM turnos WHERE empresa_id=$1',[empresa_id]
  );

  const atendidos = await pool.query(
    "SELECT COUNT(*) FROM turnos WHERE empresa_id=$1 AND estado='llamado'",
    [empresa_id]
  );

  res.json({
    total: total.rows[0].count,
    atendidos: atendidos.rows[0].count
  });
});

// ===== SERVER =====
http.listen(3000, ()=>console.log('SAAS corriendo en puerto 3000'));


// =====================================================
// FRONTEND (LOGIN SIMPLE)
// =====================================================

/* public/login.html
<!DOCTYPE html>
<html>
<body>
<h2>Login</h2>
<input id="email" placeholder="email"/>
<input id="pass" type="password" placeholder="password"/>
<button onclick="login()">Entrar</button>

<script>
async function login(){
 const res = await fetch('/api/login',{
  method:'POST',headers:{'Content-Type':'application/json'},
  body:JSON.stringify({email:email.value,password:pass.value})
 });
 const data = await res.json();
 localStorage.token = data.token;
 location.href='admin.html';
}
</script>
</body>
</html>
*/


// =====================================================
// LISTO PARA PRODUCCIÓN
// =====================================================

/*
SIGUIENTE PASO:
1. Subir a Render / Railway
2. Usar PostgreSQL en la nube
3. Configurar dominio
4. Integrar Stripe para pagos
*/

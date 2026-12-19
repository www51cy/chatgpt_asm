'use strict'
// Frozen derived natural bridge launcher. The derived source is compiled under
// the frozen bridge path so relative requires, __dirname and journal identity
// (sha256 of long/bridge.js) remain bound to the frozen origin identity.
const fs=require('fs'),path=require('path'),crypto=require('crypto'),Module=require('module')
const A=require('node:assert/strict')
const H=b=>crypto.createHash('sha256').update(b).digest('hex')
const PKG=__dirname
const ROOT=path.resolve(PKG,'../..')
const FROZEN=path.join(ROOT,'artifacts/D09_I08_ORIGIN144/long/bridge.js')
const DERIVED=path.join(PKG,'derived_bridge.source.js')
const FROZEN_SHA='2cf7519b616f237f00b17b1f22b85324e070682676d48990fa2ebdbd698dfc35'
const DERIVED_SHA='30571af8429e9e798f50e8bae52bf6499a22e091ccfc9ab9664963d2ba4c8cd5'
const frozen=fs.readFileSync(FROZEN)
const derived=fs.readFileSync(DERIVED)
A.equal(H(frozen),FROZEN_SHA,'frozen bridge sha256')
A.equal(H(derived),DERIVED_SHA,'derived bridge sha256')
const src=derived.toString('utf8')
const m=new Module(FROZEN,module)
m.filename=FROZEN
m.paths=Module._nodeModulePaths(path.dirname(FROZEN))
m._compile(src,FROZEN)

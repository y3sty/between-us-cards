import {QUESTIONS} from './questions.js';
export const STORAGE_KEY='between-us-cards.v2';
export const LANGUAGE_KEY='between-us-cards.language.v1';
export const QUESTION_BY_ID=new Map(QUESTIONS.map(q=>[q.id,q]));
export function shuffled(items,random=Math.random){const result=[...items];for(let i=result.length-1;i>0;i--){const j=Math.floor(random()*(i+1));[result[i],result[j]]=[result[j],result[i]]}return result}
export function createSession(random=Math.random){return {version:2,order:shuffled(QUESTIONS.map(q=>q.id),random),index:0,answered:0,skipped:0}}
export function validateSession(value){
 if(!value||value.version!==2||!Array.isArray(value.order)||!Number.isInteger(value.index)||!Number.isInteger(value.answered)||!Number.isInteger(value.skipped)||value.index<0||value.answered<0||value.skipped<0||value.answered+value.skipped!==value.index||value.index>value.order.length)return null;
 const expected=QUESTIONS.map(q=>q.id),ids=new Set(value.order);
 if(ids.size!==expected.length||value.order.length!==expected.length||expected.some(id=>!ids.has(id)))return null;
 return {version:2,order:[...value.order],index:value.index,answered:value.answered,skipped:value.skipped};
}
export function currentQuestion(s){return s&&s.index<s.order.length?QUESTION_BY_ID.get(s.order[s.index])||null:null}
export function advance(s,action){if(action!=='answered'&&action!=='skipped')throw new TypeError('Invalid action');if(!currentQuestion(s))return s;return {...s,index:s.index+1,[action]:s[action]+1}}
export function reshuffleRemaining(s,random=Math.random){if(!currentQuestion(s))return s;return {...s,order:[...s.order.slice(0,s.index+1),...shuffled(s.order.slice(s.index+1),random)]}}
export function loadSession(storage){try{const target=storage===undefined?globalThis.localStorage:storage;return validateSession(JSON.parse(target?.getItem(STORAGE_KEY)||'null'))}catch{return null}}
export function saveSession(s,storage){try{const target=storage===undefined?globalThis.localStorage:storage;if(!target)return false;if(s)target.setItem(STORAGE_KEY,JSON.stringify(s));else target.removeItem(STORAGE_KEY);return true}catch{return false}}
export function loadLanguage(storage){try{const target=storage===undefined?globalThis.localStorage:storage;return target?.getItem(LANGUAGE_KEY)==='cs'?'cs':'ru'}catch{return 'ru'}}
export function saveLanguage(lang,storage){if(!['ru','cs'].includes(lang))return false;try{const target=storage===undefined?globalThis.localStorage:storage;if(!target)return false;target.setItem(LANGUAGE_KEY,lang);return true}catch{return false}}

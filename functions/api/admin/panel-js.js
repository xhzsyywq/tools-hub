import { requireOwner, deny } from './_auth.js';
import panelSource from './panel-source.js';

// 后台面板 JS 鉴权下发口：仅已登录会话可取，未登录一律 403 通用响应，
// 响应体不包含任何管理接口名或面板代码片段。面板源码在同目录 panel-source.js（字符串常量）。
export async function onRequestGet({ request, env }) {
  const info = await requireOwner(request, env);
  if (!info) return deny();
  return new Response(panelSource, {
    headers: {
      'Content-Type': 'application/javascript; charset=utf-8',
      'Cache-Control': 'no-store',
      'X-Content-Type-Options': 'nosniff',
    },
  });
}

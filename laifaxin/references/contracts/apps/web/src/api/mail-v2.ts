import { postEnvelope, postEnvelopeFull } from '@/api/auth';

export type MailV2Protocol =
  | 'imap'
  | 'pop3'
  | 'oauth2_google'
  | 'oauth2_microsoft'
  | 'gmail_api'
  | 'ms_graph';
export type MailV2SyncTier = 'L1' | 'L2' | 'L3' | 'paused';
export type MailV2BackfillDays = 0 | 30 | 90 | 180 | 365;
export type MailV2AccountStatus = 'active' | 'auth_failed' | 'disabled';
export type MailV2ActionType =
  | 'mark_seen'
  | 'mark_unseen'
  | 'move'
  | 'move_to_trash'
  | 'delete_local'
  | 'tags'
  | 'set_tags'
  | 'add_tags'
  | 'remove_tags';
export type MailV2SearchScope =
  | 'all'
  | 'mail'
  | 'subject'
  | 'body'
  | 'attach_all'
  | 'attach_name'
  | 'attach';
export type MailV2MatchMode = 'fuzzy' | 'exact';
export type MailV2Direction = 'in' | 'out' | 'draft';

export interface MailV2MatchedAttachment {
  attId: string;
  filename: string;
  snippet: string;
}

export interface MailV2Folder {
  folderId: string;
  path: string;
  boxName: string;
  parent: string;
  specialUse?: string | null;
  isVirtual?: boolean;
  totalCount: number;
  unseenCount: number;
  sizeBytes?: number;
  children?: MailV2Folder[];
}

export interface MailV2Account {
  maid: string;
  uid: string;
  userid: string;
  isSystem?: boolean;
  mailAddr: string;
  mailAcc?: string;
  mailName?: string;
  protocol?: MailV2Protocol;
  reServer?: string;
  rePort?: number;
  reSsl?: boolean;
  seServer?: string;
  sePort?: number;
  seSsl?: boolean;
  syncTier?: MailV2SyncTier;
  backfillDays?: MailV2BackfillDays;
  backfillStatus?: 'phase1' | 'phase2' | 'done';
  backfillProgress?: number;
  status: MailV2AccountStatus;
  lastErrorCode?: string | null;
  lastErrorSummary?: string | null;
  lastSyncedAt?: string | null;
  totalCount?: number;
  unseenCount?: number;
  sizeBytes?: number;
  folders?: MailV2Folder[];
}

export interface MailV2StorageAccount {
  maid: string;
  isSystem: boolean;
  mailAddr: string;
  sizeBytes: number;
  totalCount: number;
  unseenCount: number;
}

export interface MailV2StorageSummary {
  totalBytes: number;
  totalCount: number;
  unseenCount: number;
  accounts: MailV2StorageAccount[];
}

export interface MailV2Attachment {
  attId: string;
  partId?: string;
  filename: string;
  contentType?: string;
  sizeBytes?: number;
  isInline?: boolean;
  contentId?: string;
  downloadUrl?: string;
}

export interface MailV2TrackingSummary {
  mailId: string;
  rawOpens: number;
  realOpens: number;
  proxyOpens: number;
  clicks: number;
  downloads: number;
  replies: number;
  firstOpenAt: string | null;
  lastOpenAt: string | null;
  lastClickAt: string | null;
  lastEventAt: string | null;
  lastCountry: string | null;
  lastCity: string | null;
  lastCityEn: string | null;
}

export type MailV2TrackingEventType = 'open' | 'click' | 'download' | 'reply';

export interface MailV2TrackingEventItem {
  eventId: string;
  eventType: MailV2TrackingEventType;
  occurredAt: string;
  recipientAddr?: string | null;
  countryCode: string | null;
  city: string | null;
  cityEn: string | null;
  clientIp?: string | null;
  ip?: string | null;
  userAgent?: string | null;
  deviceLabel: string | null;
  isProxy: boolean;
  proxyProvider: string | null;
  clickedUrl: string | null;
}

export interface MailV2TrackingDetail {
  mailId: string;
  summary: MailV2TrackingSummary;
  events: MailV2TrackingEventItem[];
}

export interface MailV2Item {
  mailId: string;
  uid: string;
  userid: string;
  maid: string;
  isSystem?: boolean;
  folderId: string;
  boxName?: string;
  parent?: string;
  threadId?: string;
  messageId?: string;
  inReplyTo?: string | null;
  referencesIds?: string[];
  subject: string;
  snippet?: string;
  fromAddr: string;
  fromName?: string;
  rawFrom?: string;
  rawTo?: string;
  replyTo?: string | null;
  toAddrs?: string[];
  ccAddrs?: string[];
  bccAddrs?: string[];
  direction?: MailV2Direction;
  countryCode?: string | null;
  geoSource?: MailV2GeoSourceKind | null;
  geoCity?: string | null;
  geoCityEn?: string | null;
  status: number;
  flags?: string[];
  tags?: string[];
  sortingCat?: string | null;
  hasAttach?: boolean;
  sizeBytes?: number;
  remoteDeleted?: boolean;
  receivedAt: string | number;
  attachments?: MailV2Attachment[];
  matchSnippet?: string;
  matchedAttachments?: MailV2MatchedAttachment[];
  tracking?: MailV2TrackingSummary;
}

export interface MailV2Detail extends MailV2Item {
  bodyMode?: 'inline' | 'presign';
  bodyUrl?: string;
  bodyExpiresAt?: number;
  html: string;
  text: string;
  inlineCidMap?: Record<string, string>;
}

export interface MailV2ListQuery {
  maid?: string;
  folderId?: string;
  boxName?: string;
  parent?: string;
  status?: number;
  remoteDeleted?: boolean;
  hasAttach?: boolean;
  tag?: string;
  allAddr?: string;
  domain?: string;
  toDomain?: string;
  direction?: MailV2Direction;
  countryCode?: string;
  fromAddr?: string;
  toAddr?: string;
  attachExt?: string;
  minSizeBytes?: number;
  maxSizeBytes?: number;
  dateFrom?: number;
  dateTo?: number;
  keyword?: string;
  searchScope?: MailV2SearchScope;
  matchMode?: MailV2MatchMode;
  page?: number;
  pageSize?: number;
  cursor?: string;
  sort?: 'desc' | 'asc';
  owners?: string[];
}

export interface MailV2ListResult {
  list: MailV2Item[];
  total: number;
  totalIsEstimate?: boolean;
  hasMore?: boolean;
  nextCursor?: string;
  unseen: number;
  page: number;
  pageSize: number;
}

export interface MailV2SearchFacets {
  total: number;
  totalIsEstimate?: boolean;
  senders: Array<{ addr: string; name: string; count: number }>;
  folders: Array<{ maid: string; folderId: string; boxName: string; count: number }>;
  dateBuckets: {
    d1: number;
    d3: number;
    d7: number;
    d14: number;
    d30: number;
    d90: number;
    d365: number;
  };
  attachments: {
    withAttach: number;
    withoutAttach: number;
  };
  readStatus: {
    read: number;
    unread: number;
  };
}

export interface MailV2ServerConfig {
  mailAddr: string;
  reServer: string;
  rePort: number;
  reSsl: boolean;
  seServer: string;
  sePort: number;
  seSsl: boolean;
  authType?: string;
}

export interface MailV2ProbeInput {
  maid?: string;
  protocol?: MailV2Protocol;
  reServer: string;
  rePort: number;
  reSsl: boolean;
  seServer: string;
  sePort: number;
  seSsl: boolean;
  mailAddr?: string;
  mailAcc?: string;
  mailPass?: string;
}

export interface MailV2ProbeChannel {
  ok: boolean;
  code?: string;
  message?: string;
  suggestion?: string;
  rawMessage?: string;
  recommendedPort?: number;
  recommendedSsl?: boolean;
  uidValidity?: string;
  messages?: number;
}

export interface MailV2ProbeResult {
  imap: MailV2ProbeChannel;
  smtp: MailV2ProbeChannel;
}

export interface MailV2AccountAddInput {
  mailAddr: string;
  mailAcc: string;
  mailPass: string;
  mailName?: string;
  protocol?: MailV2Protocol;
  reServer: string;
  rePort: number;
  reSsl: boolean;
  seServer: string;
  sePort: number;
  seSsl: boolean;
  syncTier?: MailV2SyncTier;
  backfillDays?: MailV2BackfillDays;
  skipProbe?: boolean;
}

export interface MailV2AccountSaveInput {
  maid: string;
  mailName?: string;
  mailAcc?: string;
  mailPass?: string;
  reServer?: string;
  rePort?: number;
  reSsl?: boolean;
  seServer?: string;
  sePort?: number;
  seSsl?: boolean;
  syncTier?: MailV2SyncTier;
  backfillDays?: MailV2BackfillDays;
  status?: MailV2AccountStatus;
}

export interface MailV2PresignResult {
  attId?: string;
  mailId?: string;
  filename?: string;
  url: string;
  expiresAt: number;
  contentDisposition: string;
}

export interface MailV2ActionResult {
  total: number;
  succeeded: number;
  failed: number;
  errors: Array<{ mailId: string; code: string; message: string }>;
}

export interface MailV2BatchJobInput {
  action:
    | 'mark_seen'
    | 'mark_unseen'
    | 'move'
    | 'move_to_trash'
    | 'delete_local'
    | 'set_tags'
    | 'add_tags'
    | 'remove_tags';
  maid?: string;
  folderId?: string;
  boxName?: string;
  parent?: string;
  tag?: string;
  status?: number;
  hasAttach?: boolean;
  syncLimit?: number;
  targetFolderId?: string;
  tags?: string[];
}

export interface MailV2BatchJobRow {
  jobId: string;
  status: 'pending' | 'running' | 'completed' | 'failed' | 'cancelled';
  action: string;
  totalEst: number;
  processedCnt: number;
  changedCnt: number;
  errorMsg?: string | null;
  createdAt?: string;
  updatedAt?: string;
}

export interface MailV2BatchJobCreateResult {
  jobId: string | null;
  status: string;
  async: boolean;
  job?: MailV2BatchJobRow | null;
  totalEst?: number;
  processed?: number;
  changed?: number;
  writebackQueued?: boolean;
}

export interface MailV2SendAttachment {
  userAttId?: string;
  /** 引用原邮件附件（转发 / 回复时「带上原附件」），服务端校验归属后解析 */
  sourceMailId?: string;
  sourceAttId?: string;
  filename?: string;
  contentType?: string;
  contentBase64?: string;
}

export type MailV2UserAttachmentCategory = 'doc' | 'image' | 'archive' | 'other';

export interface MailV2UserAttachment {
  userAttId: string;
  filename: string;
  contentType: string;
  sizeBytes: number;
  category: MailV2UserAttachmentCategory;
  source: 'upload' | 'compose';
  useCount: number;
  lastUsedAt: string | null;
  createdAt: string;
  updatedAt: string;
}

export interface MailV2UserAttachmentLimits {
  maxFileBytes: number;
  maxSendTotalBytes: number;
  maxCountPerUser: number;
  maxBytesPerUser: number;
}

export interface MailV2UserAttachmentListQuery {
  keyword?: string;
  category?: 'all' | MailV2UserAttachmentCategory;
  page?: number;
  pageSize?: number;
}

export interface MailV2UserAttachmentListResult {
  items: MailV2UserAttachment[];
  total: number;
  totalBytes: number;
  page: number;
  pageSize: number;
  limits?: MailV2UserAttachmentLimits;
}

export interface MailV2UserAttachmentUploadInput {
  filename: string;
  contentType?: string;
  contentBase64: string;
  source?: 'upload' | 'compose';
  maid?: string;
}

export interface MailV2UserAttachmentUploadResult {
  attachment: MailV2UserAttachment;
  deduplicated: boolean;
}

export interface MailV2UserAttachmentPresignResult {
  userAttId: string;
  filename: string;
  url: string;
  expiresAt: number;
  contentDisposition: string;
}

export interface MailV2TrackOptions {
  open?: boolean;
  click?: boolean;
}

export interface MailV2ContactProfile {
  email: string;
  firstName?: string;
  lastName?: string;
  fullName?: string;
  position?: string;
  companyName?: string;
  companyCity?: string;
  companyDomain?: string;
}

export interface MailV2SendInput {
  maid: string;
  sender?: string;
  to: string | string[];
  cc?: string | string[];
  bcc?: string | string[];
  replyTo?: string;
  senderName?: string;
  subject: string;
  html: string;
  text?: string;
  inReplyTo?: string;
  references?: string[];
  attachments?: MailV2SendAttachment[];
  saveToLibrary?: boolean;
  appendSent?: boolean;
  track?: boolean;
  trackOptions?: MailV2TrackOptions;
  separate?: boolean;
  separateOverrides?: Record<string, { subject?: string; html?: string; text?: string }>;
  urgent?: boolean;
  requestReadReceipt?: boolean;
  clientRequestId?: string;
  priority?: 'interactive' | 'bulk';
  scheduledAt?: string | number;
  scheduledTimezone?: string;
  draftId?: string;
  sendSource?: 'web_compose' | 'ai_api' | 'openapi_mcp' | 'ai_own' | 'campaign' | 'sequence';
  dedicatedOutreachMailbox?: boolean;
}

export type MailV2SendJobStatus =
  | 'queued'
  | 'dispatching'
  | 'sending'
  | 'sent'
  | 'failed'
  | 'uncertain'
  | 'cancelled';

export interface MailV2SendJobRow {
  jobId: string;
  uid: string;
  userid: string;
  maid: string;
  mailId: string;
  messageId: string;
  priority: 'interactive' | 'bulk';
  status: MailV2SendJobStatus;
  fromAddr: string;
  senderName: string;
  toAddrs: string[];
  ccAddrs: string[];
  bccAddrs: string[];
  subject: string;
  snippet: string;
  appendSent: boolean;
  appendStatus: 'skipped' | 'pending' | 'appended' | 'failed';
  attachCount: number;
  attempt: number;
  maxAttempts: number;
  scheduledAt?: string | null;
  scheduledTimezone?: string | null;
  nextRunAt: string;
  dispatchedAt?: string | null;
  sendingStartedAt?: string | null;
  completedAt?: string | null;
  smtpResponse?: string | null;
  errorCode?: string | null;
  errorCategory?: 'transient' | 'rate_limit' | 'auth' | 'permanent' | 'uncertain' | null;
  errorMessage?: string | null;
  createdAt: string;
  updatedAt: string;
}

export interface MailV2SendJobsListResult {
  items: MailV2SendJobRow[];
  total: number;
  page: number;
  pageSize: number;
}

export interface MailV2SeparateSendJobItem {
  recipient: string;
  success: boolean;
  accepted?: boolean;
  deduplicated?: boolean;
  jobId?: string;
  status?: MailV2SendJobStatus;
  mailId?: string;
  messageId?: string;
  scheduledAt?: string | null;
  scheduledTimezone?: string | null;
  error?: string;
}

export interface MailV2SendResult {
  success: boolean;
  separate?: boolean;
  batchId?: string;
  total?: number;
  succeeded?: number;
  failed?: number;
  jobs?: MailV2SeparateSendJobItem[];
  accepted?: boolean;
  deduplicated?: boolean;
  jobId?: string;
  status?: MailV2SendJobStatus;
  priority?: 'interactive' | 'bulk';
  queuedAhead?: number;
  scheduledAt?: string | null;
  scheduledTimezone?: string | null;
  mailId?: string;
  folderId?: string;
  messageId?: string;
  appended?: boolean;
}

export const MAIL_V2_PAGE_SIZE = 20;

export const getMailV2ServerConfig = (email: string) =>
  postEnvelope<MailV2ServerConfig>('/mails-v2/server-config', { email });

export const listMailV2Accounts = (params?: { owners?: string[]; includeDisabled?: boolean }) =>
  postEnvelope<MailV2Account[]>('/mails-v2/accounts', params ?? {}).then((res) =>
    Array.isArray(res) ? res : [],
  );

export const getMailV2TagUnreadCounts = (params?: { owners?: string[] }) =>
  postEnvelope<{ counts?: Record<string, number> }>('/mails-v2/tag-unread-counts', params ?? {})
    .then((res) => {
      const raw = res?.counts;
      if (!raw || typeof raw !== 'object') return {} as Record<string, number>;
      const out: Record<string, number> = {};
      for (const [k, v] of Object.entries(raw)) {
        const n = Number(v);
        if (k && Number.isFinite(n) && n > 0) out[k] = Math.floor(n);
      }
      return out;
    })
    .catch(() => ({}) as Record<string, number>);

export const probeMailV2Account = (input: MailV2ProbeInput) =>
  postEnvelopeFull<MailV2ProbeResult>('/mails-v2/account-probe', { ...input });

export const addMailV2Account = (input: MailV2AccountAddInput) =>
  postEnvelopeFull<{
    account?: MailV2Account;
    probe?: MailV2ProbeResult;
    suggestion?: string;
  }>('/mails-v2/account-add', { ...input });

export const saveMailV2Account = (input: MailV2AccountSaveInput) =>
  postEnvelopeFull<{ account?: MailV2Account }>('/mails-v2/account-save', { ...input });

export const deleteMailV2Account = (maid: string) =>
  postEnvelope<{ maid: string; status: string }>('/mails-v2/account-delete', { maid });

export const syncMailV2Account = (maid: string) =>
  postEnvelope<{ queued: boolean; taskId?: string; message?: string }>('/mails-v2/account-sync', {
    maid,
  });

export const listMailV2 = (query: MailV2ListQuery) =>
  postEnvelope<MailV2ListResult>('/mails-v2/list', {
    page: query.page ?? 1,
    pageSize: query.pageSize ?? MAIL_V2_PAGE_SIZE,
    sort: query.sort ?? 'desc',
    ...(query.cursor?.trim() ? { cursor: query.cursor.trim() } : {}),
    ...(query.maid ? { maid: query.maid } : {}),
    ...(query.folderId ? { folderId: query.folderId } : {}),
    ...(query.boxName ? { boxName: query.boxName } : {}),
    ...(query.parent !== undefined ? { parent: query.parent } : {}),
    ...(typeof query.status === 'number' ? { status: query.status } : {}),
    ...(typeof query.remoteDeleted === 'boolean' ? { remoteDeleted: query.remoteDeleted } : {}),
    ...(typeof query.hasAttach === 'boolean' ? { hasAttach: query.hasAttach } : {}),
    ...(query.tag ? { tag: query.tag } : {}),
    ...(query.allAddr ? { allAddr: query.allAddr } : {}),
    ...(query.domain?.trim() ? { domain: query.domain.trim() } : {}),
    ...(query.toDomain?.trim() ? { toDomain: query.toDomain.trim() } : {}),
    ...(query.direction ? { direction: query.direction } : {}),
    ...(query.countryCode?.trim() ? { countryCode: query.countryCode.trim().toUpperCase() } : {}),
    ...(query.fromAddr?.trim() ? { fromAddr: query.fromAddr.trim() } : {}),
    ...(query.toAddr?.trim() ? { toAddr: query.toAddr.trim() } : {}),
    ...(query.attachExt?.trim() ? { attachExt: query.attachExt.trim() } : {}),
    ...(typeof query.minSizeBytes === 'number' ? { minSizeBytes: query.minSizeBytes } : {}),
    ...(typeof query.maxSizeBytes === 'number' ? { maxSizeBytes: query.maxSizeBytes } : {}),
    ...(typeof query.dateFrom === 'number' ? { dateFrom: query.dateFrom } : {}),
    ...(typeof query.dateTo === 'number' ? { dateTo: query.dateTo } : {}),
    ...(query.keyword?.trim() ? { keyword: query.keyword.trim() } : {}),
    ...(query.keyword?.trim() && query.searchScope ? { searchScope: query.searchScope } : {}),
    ...(query.matchMode ? { matchMode: query.matchMode } : {}),
    ...(query.owners?.length ? { owners: query.owners } : {}),
  }).then(
    (res) =>
      res ?? {
        list: [],
        total: 0,
        unseen: 0,
        page: query.page ?? 1,
        pageSize: query.pageSize ?? MAIL_V2_PAGE_SIZE,
      },
  );

export const getMailV2SearchFacets = (query: MailV2ListQuery) =>
  postEnvelope<MailV2SearchFacets>('/mails-v2/search-facets', {
    ...(query.maid ? { maid: query.maid } : {}),
    ...(query.folderId ? { folderId: query.folderId } : {}),
    ...(query.boxName ? { boxName: query.boxName } : {}),
    ...(query.parent !== undefined ? { parent: query.parent } : {}),
    ...(typeof query.status === 'number' ? { status: query.status } : {}),
    ...(typeof query.remoteDeleted === 'boolean' ? { remoteDeleted: query.remoteDeleted } : {}),
    ...(typeof query.hasAttach === 'boolean' ? { hasAttach: query.hasAttach } : {}),
    ...(query.tag ? { tag: query.tag } : {}),
    ...(query.allAddr ? { allAddr: query.allAddr } : {}),
    ...(query.domain?.trim() ? { domain: query.domain.trim() } : {}),
    ...(query.toDomain?.trim() ? { toDomain: query.toDomain.trim() } : {}),
    ...(query.direction ? { direction: query.direction } : {}),
    ...(query.countryCode?.trim() ? { countryCode: query.countryCode.trim().toUpperCase() } : {}),
    ...(query.fromAddr?.trim() ? { fromAddr: query.fromAddr.trim() } : {}),
    ...(query.toAddr?.trim() ? { toAddr: query.toAddr.trim() } : {}),
    ...(query.attachExt?.trim() ? { attachExt: query.attachExt.trim() } : {}),
    ...(typeof query.minSizeBytes === 'number' ? { minSizeBytes: query.minSizeBytes } : {}),
    ...(typeof query.maxSizeBytes === 'number' ? { maxSizeBytes: query.maxSizeBytes } : {}),
    ...(typeof query.dateFrom === 'number' ? { dateFrom: query.dateFrom } : {}),
    ...(typeof query.dateTo === 'number' ? { dateTo: query.dateTo } : {}),
    ...(query.keyword?.trim() ? { keyword: query.keyword.trim() } : {}),
    ...(query.keyword?.trim() && query.searchScope ? { searchScope: query.searchScope } : {}),
    ...(query.matchMode ? { matchMode: query.matchMode } : {}),
    ...(query.owners?.length ? { owners: query.owners } : {}),
  }).then(
    (res) =>
      res ?? {
        total: 0,
        totalIsEstimate: false,
        senders: [],
        folders: [],
        dateBuckets: { d1: 0, d3: 0, d7: 0, d14: 0, d30: 0, d90: 0, d365: 0 },
        attachments: { withAttach: 0, withoutAttach: 0 },
        readStatus: { read: 0, unread: 0 },
      },
  );

/**
 * Fetches mail detail using zero-server-bandwidth `bodyMode: 'presign'` when available.
 * If the server returns a short-lived presigned OSS body JSON URL, the browser fetches it
 * directly (`credentials: 'omit'`), falling back seamlessly to `bodyMode: 'inline'` on error.
 */
export const getMailV2Detail = async (
  mailId: string,
  markSeen = true,
  bodyMode: 'inline' | 'presign' = 'presign',
): Promise<MailV2Detail> => {
  const detail = await postEnvelope<MailV2Detail>('/mails-v2/detail', {
    mailId,
    markSeen,
    bodyMode,
  });
  if (detail && detail.bodyMode === 'presign' && detail.bodyUrl) {
    try {
      const resp = await fetch(detail.bodyUrl, { credentials: 'omit' });
      if (!resp.ok) {
        throw new Error(`Presigned body HTTP ${resp.status}`);
      }
      const bodyJson = (await resp.json()) as {
        html?: string;
        text?: string;
        inlineCidMap?: Record<string, string>;
      };
      return {
        ...detail,
        html: typeof bodyJson.html === 'string' ? bodyJson.html : '',
        text: typeof bodyJson.text === 'string' ? bodyJson.text : '',
        inlineCidMap:
          bodyJson.inlineCidMap && typeof bodyJson.inlineCidMap === 'object'
            ? bodyJson.inlineCidMap
            : {},
      };
    } catch {
      return postEnvelope<MailV2Detail>('/mails-v2/detail', {
        mailId,
        markSeen: false,
        bodyMode: 'inline',
      });
    }
  }
  return detail;
};

export const presignMailV2Attachment = (mailId: string, attId: string) =>
  postEnvelope<MailV2PresignResult>('/mails-v2/attachment-presign', { mailId, attId });

export const performMailV2Action = (input: {
  mailIds: string[];
  action: MailV2ActionType;
  targetFolderId?: string;
  tags?: string[];
}) => postEnvelope<MailV2ActionResult>('/mails-v2/action', input);

export const createMailV2BatchJob = (input: MailV2BatchJobInput) =>
  postEnvelope<MailV2BatchJobCreateResult>('/mails-v2/batch-job', { ...input });

export const getMailV2BatchJobStatus = (jobId: string) =>
  postEnvelope<MailV2BatchJobRow>('/mails-v2/batch-job-status', { jobId });

export const cancelMailV2BatchJob = (jobId: string) =>
  postEnvelope<MailV2BatchJobRow>('/mails-v2/batch-job-cancel', { jobId });

export const sendMailV2 = (input: MailV2SendInput) =>
  postEnvelopeFull<MailV2SendResult>('/mails-v2/send', {
    ...input,
    sendSource: input.sendSource ?? 'web_compose',
  });

export const listMailV2SendJobs = (params?: {
  maid?: string;
  status?: MailV2SendJobStatus;
  statuses?: MailV2SendJobStatus[];
  page?: number;
  pageSize?: number;
}) =>
  postEnvelope<MailV2SendJobsListResult>('/mails-v2/send-jobs', {
    page: params?.page ?? 1,
    pageSize: params?.pageSize ?? 10,
    ...(params?.maid ? { maid: params.maid } : {}),
    ...(params?.status ? { status: params.status } : {}),
    ...(params?.statuses?.length ? { statuses: params.statuses } : {}),
  }).then(
    (res) =>
      res ?? {
        items: [],
        total: 0,
        page: params?.page ?? 1,
        pageSize: params?.pageSize ?? 10,
      },
  );

export const getMailV2SendJobStatus = (jobId: string) =>
  postEnvelope<MailV2SendJobRow>('/mails-v2/send-job-status', { jobId });

export const retryMailV2SendJob = (jobId: string, confirmUncertain = false) =>
  postEnvelopeFull<MailV2SendJobRow>('/mails-v2/send-job-retry', { jobId, confirmUncertain });

export const cancelMailV2SendJob = (jobId: string) =>
  postEnvelopeFull<MailV2SendJobRow>('/mails-v2/send-job-cancel', { jobId });

export const reportMailV2Sorting = (mailId: string) =>
  postEnvelope<{ mailId: string; tags?: string[] }>('/mails-v2/sorting-report', { mailId });

export type MailV2StatsRange = 'today' | '7d' | '30d' | '90d' | '1y';

export type MailV2GeoSourceKind = 'ip' | 'cctld' | 'header_ip' | 'relay_ip' | 'tz' | 'crm';

export type MailV2BounceReasonCategory =
  | 'user_unknown'
  | 'invalid_domain'
  | 'spam_blocked'
  | 'rate_limit'
  | 'auth_error'
  | 'other';

export interface MailV2StatsDigestSettings {
  uid: string;
  enabled: boolean;
  weekday: number; // 1=Mon .. 7=Sun
  sendHour: number; // 0..23 Beijing time
  recipients: string[];
  updatedBy?: string;
  lastSentAt: string | null;
  updatedAt?: string;
}

export interface MailV2StatsDigestSaveInput {
  enabled: boolean;
  weekday: number;
  sendHour: number;
  recipients: string[];
}

export interface MailV2StatsDigestTestInput {
  recipients?: string[];
  weekday?: number;
  sendHour?: number;
}

export interface MailV2StatsDigestTestResult {
  sentCount: number;
  failedCount: number;
  failedRecipients: string[];
  subject: string;
}

export type MailV2MemberAccessAction = 'view_mail' | 'attach_download' | 'eml_download';
export type MailV2MemberAccessFileType = 'pdf' | 'excel' | 'archive' | 'eml' | 'other';
export type MailV2MemberAccessRiskLevel = 'normal' | 'warn' | 'high';
export type MailV2MemberAccessRiskReason =
  | 'high_daily_download'
  | 'cross_owner_download'
  | 'baseline_spike'
  | 'cross_owner_view';

export interface MailV2TeamMemberAccess {
  summary: {
    totalViews: number;
    uniqueViewedMails: number;
    totalAttachDownloads: number;
    totalAttachBytes: number;
    totalEmlDownloads: number;
    totalEmlBytes: number;
    totalDownloads: number;
    totalDownloadBytes: number;
    crossOwnerViews: number;
    crossOwnerDownloads: number;
    crossOwnerMembers: number;
    riskMemberCount: number;
    prevTotalViews: number;
    prevTotalDownloads: number;
    viewsDeltaPct: number | null;
    downloadsDeltaPct: number | null;
  };
  trend: Array<{
    bucket: string;
    views: number;
    downloads: number;
  }>;
  fileTypes: Array<{
    type: MailV2MemberAccessFileType;
    count: number;
    bytes: number;
    pct: number;
  }>;
  members: Array<{
    userid: string;
    displayName?: string;
    uniqueViews: number;
    totalViews: number;
    attachDownloads: number;
    attachBytes: number;
    emlDownloads: number;
    emlBytes: number;
    totalDownloads: number;
    totalDownloadBytes: number;
    crossOwnerViews: number;
    crossOwnerDownloads: number;
    peakDailyDownloads: number;
    baselineDailyDownloads: number;
    riskLevel: MailV2MemberAccessRiskLevel;
    riskReasons: MailV2MemberAccessRiskReason[];
    lastActiveAt: string | null;
  }>;
}

export interface MailV2MemberAccessLogItem {
  logId: string;
  actorUserid: string;
  actorDisplayName?: string;
  action: MailV2MemberAccessAction;
  mailId: string;
  maid: string;
  ownerUserid: string;
  ownerDisplayName?: string;
  ownerMailAddr: string;
  isCrossOwner: boolean;
  subject: string;
  attId: string;
  filename: string;
  fileType: MailV2MemberAccessFileType | '';
  sizeBytes: number;
  clientIp: string;
  ipLocation: string;
  occurredAt: string;
}

export interface MailV2MemberAccessLogsQuery {
  range?: MailV2StatsRange;
  actorUserid?: string;
  action?: 'all' | 'downloads' | MailV2MemberAccessAction;
  crossOnly?: boolean;
  page?: number;
  pageSize?: number;
}

export interface MailV2MemberAccessLogsResult {
  items: MailV2MemberAccessLogItem[];
  total: number;
  page: number;
  pageSize: number;
}

export interface MailV2GeoCountryMetric {
  code: string;
  nameZh: string;
  nameEn: string;
  continent: string;
  x: number;
  y: number;
  count: number;
  secondaryCount: number;
  pct: number;
  primarySource: 'cctld' | 'header_ip' | 'ip';
  sourceBreakdown?: { cctld: number; headerIp: number };
}

export interface MailV2GeoModeBreakdown {
  totalCount: number;
  totalSecondary: number;
  coveredCountries: number;
  continents: Array<{
    continent: string;
    count: number;
    pct: number;
  }>;
  countries: MailV2GeoCountryMetric[];
}

export interface MailV2GeoCountryDomainsQuery {
  range?: MailV2StatsRange;
  maid?: string;
  owners?: string[];
  countryCode: string;
  limit?: number;
}

export interface MailV2GeoCountryDomainsResponse {
  countryCode: string;
  nameZh: string;
  nameEn: string;
  continent: string;
  range: MailV2StatsRange;
  totalInbound: number;
  totalDomains: number;
  domains: Array<{
    domain: string;
    received: number;
    sent: number;
    total: number;
    opened: number;
    replied: number;
    geoSource: 'cctld' | 'header_ip' | 'ip';
    lastContactAt: string;
  }>;
}

export interface MailV2StatsQuery {
  range?: MailV2StatsRange;
  maid?: string;
  owners?: string[];
  refresh?: boolean;
}

export interface MailV2StatsResponse {
  range: MailV2StatsRange;
  generatedAt: string;
  cached?: boolean;
  scope: {
    uid: string;
    maid?: string;
    totalAccounts: number;
    totalBytes: number;
    totalMessages: number;
    totalUnseen: number;
    remoteDeletedCount: number;
  };
  sales: {
    kpis: {
      received: number;
      sent: number;
      delivered: number;
      bounced: number;
      bounceRate: number;
      unread: number;
      pendingReply: number;
      readNotReplied: number;
      opened: number;
      clicked: number;
      downloaded: number;
      replied: number;
      openRate: number;
      clickRate: number;
      downloadRate: number;
      replyRate: number;
      avgFirstResponseSec: number;
      slaWithin2hRate: number;
      overdue24hCount: number;
    };
    trend: Array<{
      bucket: string;
      received: number;
      sent: number;
      replied: number;
    }>;
    funnel: Array<{
      key: 'sent' | 'delivered' | 'opened' | 'engaged' | 'replied';
      count: number;
      rate: number;
    }>;
    openHeatmap: number[][];
    recommendedWindow: string;
    inboundHeatmap?: number[][];
    recommendedInboundWindow?: string;
    deltas?: {
      receivedPct: number | null;
      sentPct: number | null;
      openRateDiff: number | null;
      replyRateDiff: number | null;
      avgFirstResponsePct: number | null;
      prevReceived: number;
      prevSent: number;
    };
    readNotRepliedLeads: Array<{
      mailId: string;
      maid: string;
      subject: string;
      toAddr: string;
      domain: string;
      readed: number;
      clicked: number;
      downed: number;
      sentAt: string;
      hoursWaiting: number;
    }>;
    overdueInboundCount?: number;
    overdueInboundCapped?: boolean;
    overdueInboundMails?: Array<{
      mailId: string;
      maid: string;
      subject: string;
      fromAddr: string;
      fromName: string;
      domain: string;
      countryCode: string | null;
      tags: string[];
      receivedAt: string;
      hoursWaiting: number;
      isUnread: boolean;
    }>;
  };
  customers: {
    lifecycle: {
      newlyContactedDomains: number;
      activeDomains: number;
      sleepingDomains: number;
      totalUniqueDomains: number;
    };
    b2bLifecycle?: {
      newlyContactedDomains: number;
      activeDomains: number;
      sleepingDomains: number;
      totalUniqueDomains: number;
    };
    topDomains: Array<{
      domain: string;
      received: number;
      sent: number;
      total: number;
      opened: number;
      replied: number;
      replyRate: number;
      lastContactAt: string;
      countryCode: string | null;
      isFreemail?: boolean;
    }>;
    allTopDomains?: Array<{
      domain: string;
      received: number;
      sent: number;
      total: number;
      opened: number;
      replied: number;
      replyRate: number;
      lastContactAt: string;
      countryCode: string | null;
      isFreemail?: boolean;
    }>;
    dormantDomains?: Array<{
      domain: string;
      received: number;
      sent: number;
      total: number;
      lastContactAt: string;
      daysSilent: number;
      countryCode: string | null;
    }>;
    languages?: Array<{
      lang: string;
      count: number;
      pct: number;
      prevCount?: number;
      growthPct?: number | null;
    }>;
    inquiryPipeline?: {
      totalInquiry: number;
      prevTotalInquiry: number;
      inquiryGrowthPct: number | null;
      stages: Array<{
        key: string;
        label?: string;
        color?: string;
        count: number;
        pct: number;
      }>;
      weeklyTrend: Array<{
        week: string;
        count: number;
      }>;
    };
    categories: Array<{
      key: string;
      label?: string;
      color?: string;
      count: number;
      pct: number;
    }>;
    attachments: {
      totalFiles: number;
      totalBytes: number;
      largeMailCount: number;
      byType: {
        pdf: { count: number; bytes: number };
        excel: { count: number; bytes: number };
        image: { count: number; bytes: number };
        other: { count: number; bytes: number };
      };
    };
  };
  team: {
    enabled: boolean;
    members: Array<{
      userid: string;
      displayName?: string;
      received: number;
      sent: number;
      opened: number;
      replied: number;
      openRate: number;
      replyRate: number;
      avgFirstResponseSec: number;
      slaWithin2hRate?: number;
      overdue24hCount: number;
      unreadCount: number;
    }>;
    slaBuckets: {
      lt1h: number;
      h1to4: number;
      h4to24: number;
      gt24h: number;
      total: number;
    };
    collisions: Array<{
      domain: string;
      memberCount: number;
      totalMails: number;
      members: Array<{ userid: string; displayName?: string; count: number }>;
    }>;
    memberAccess?: MailV2TeamMemberAccess;
  };
  health?: {
    summary: {
      activeAccounts: number;
      authFailedAccounts: number;
      totalAccounts: number;
      queueSent: number;
      queueFailed: number;
      queuePending: number;
      queueSuccessRate: number | null;
      totalBounced: number;
      hardBounces: number;
      softBounces: number;
      bounceRate: number | null;
      totalBytes: number;
      emlBytes: number;
      bodyBytes: number;
      attachBytes: number;
    };
    accounts: Array<{
      maid: string;
      mailAddr: string;
      mailName: string;
      protocol: string;
      status: string;
      lastSyncedAt: string | null;
      lastErrorSummary: string | null;
      sent: number;
      received: number;
      bounced: number;
      bounceRate: number | null;
      opened: number;
      openRate: number | null;
      replied: number;
      replyRate: number | null;
      totalMessages: number;
      unseenCount: number;
      sizeBytes: number;
    }>;
    bounces: {
      hardCount: number;
      softCount: number;
      reasons: Array<{
        category: MailV2BounceReasonCategory;
        count: number;
        pct: number;
        isHard: boolean;
      }>;
      recentItems: Array<{
        id: string;
        source: 'send_job' | 'mail';
        maid: string;
        recipient: string;
        domain: string;
        reasonCategory: MailV2BounceReasonCategory;
        errorMessage: string;
        isHard: boolean;
        occurredAt: string;
        mailId?: string;
      }>;
      topDomains: Array<{
        domain: string;
        count: number;
        hardCount: number;
        softCount: number;
      }>;
    };
  };
  geo: {
    coveredCountries: number;
    proxyFiltered: boolean;
    geoipReady?: boolean;
    inbound?: MailV2GeoModeBreakdown & {
      totalInboundMails: number;
      coveragePct: number;
      sources: { cctld: number; headerIp: number };
    };
    open?: MailV2GeoModeBreakdown;
    click?: MailV2GeoModeBreakdown;
    sources: {
      crm: number;
      ip: number;
      cctld: number;
      tz: number;
      headerIp?: number;
    };
    continents: Array<{
      continent: string;
      count: number;
      pct: number;
    }>;
    countries: Array<{
      code: string;
      nameZh: string;
      nameEn: string;
      continent: string;
      x: number;
      y: number;
      domains: number;
      received: number;
      sent: number;
      total: number;
      pct: number;
      opened: number;
      openPv?: number;
      clicked?: number;
      clickPv?: number;
      replied: number;
      openRate: number;
      replyRate: number;
      primarySource: MailV2GeoSourceKind;
    }>;
  };
}

export const getMailV2Storage = (owners?: string[]) =>
  postEnvelope<MailV2StorageSummary>('/mails-v2/storage', {
    ...(owners?.length ? { owners } : {}),
  });

export type MailV2OmnichannelKey = 'work_manual' | 'ai_api' | 'campaign' | 'sequence';
export type MailV2SendViaFilter = 'all' | 'own_mailbox' | 'platform_relay';
export type MailV2SalesChannelMode = 'manual' | 'ai_api' | 'combined';

export interface MailV2ChannelMetricCard {
  channel: MailV2OmnichannelKey;
  received: number;
  sent: number;
  delivered: number;
  deliveryRate: number;
  bounced: number;
  hardBounce: number;
  softBounce: number;
  bounceRate: number;
  aiBlocked: number;
  unsub: number;
  spam: number;
  rawOpened: number;
  rawOpenRate: number;
  realOpened: number;
  realOpenRate: number;
  clicked: number;
  clickRate: number;
  downed: number;
  replied: number;
  replyRate: number;
  avgFirstResponseSec: number;
  slaWithin2hRate: number;
}

export interface MailV2AiSubSourceItem {
  aiSubSource: 'openapi_mcp' | 'ai_own' | 'heuristic_p1' | '';
  sendVia: 'own_mailbox' | 'platform_relay';
  sent: number;
  delivered: number;
  deliveryRate: number;
  rawOpened: number;
  rawOpenRate: number;
  realOpened: number;
  realOpenRate: number;
  clicked: number;
  clickRate: number;
  replied: number;
  replyRate: number;
  bounced: number;
  bounceRate: number;
}

export interface MailV2OmnichannelTrendBucket {
  bucket: string;
  manualSent: number;
  aiSent: number;
  campaignSent: number;
  sequenceSent: number;
  manualReplied: number;
  aiReplied: number;
  campaignReplied: number;
  sequenceReplied: number;
}

export interface MailV2CrossChannelLead {
  mailId: string;
  maid: string;
  channel: MailV2OmnichannelKey;
  sourceId: string | null;
  sourceLabel: string | null;
  stepNo: number | null;
  subject: string;
  toAddr: string;
  domain: string;
  rawOpens: number;
  realOpens: number;
  clicks: number;
  downloads: number;
  waitingHours: number;
  intentScore: number;
}

export interface MailV2MailboxBounceAttribution {
  maid: string;
  sendVia: 'own_mailbox' | 'platform_relay';
  totalSent: number;
  totalBounced: number;
  totalBounceRate: number;
  manualBounceRate: number;
  aiBounceRate: number;
  campaignBounceRate: number;
  sequenceBounceRate: number;
}

export interface MailV2OmnichannelStatsResponse {
  engine: 'doris' | 'pg';
  range: MailV2StatsRange;
  sendVia: MailV2SendViaFilter;
  filterMpp: boolean;
  generatedAt: string;
  hasLegacyApprox: boolean;
  summary: {
    totalSent: number;
    totalDelivered: number;
    deliveryRate: number;
    totalBounced: number;
    bounceRate: number;
    rawOpened: number;
    rawOpenRate: number;
    realOpened: number;
    realOpenRate: number;
    mppProxyDiffPp: number;
    clicked: number;
    clickRate: number;
    downed: number;
    replied: number;
    replyRate: number;
    automatedReplySharePct: number;
    aiSendSharePct: number;
    aiBlocked: number;
  };
  channels: MailV2ChannelMetricCard[];
  aiSources: MailV2AiSubSourceItem[];
  trend: MailV2OmnichannelTrendBucket[];
  highIntentLeads: MailV2CrossChannelLead[];
  bounceByMailbox: MailV2MailboxBounceAttribution[];
}

export interface MailV2CampaignQualitySummary {
  sent: number;
  delivered: number;
  deliveryRate: number;
  bounced: number;
  bounceRate: number;
  rawOpened: number;
  rawOpenRate: number;
  realOpened: number;
  realOpenRate: number;
  clicked: number;
  clickRate: number;
  replied: number;
  replyRate: number;
}

export interface MailV2CampaignTaskRow {
  gtid: string;
  taskName: string;
  sendVia: 'own_mailbox' | 'platform_relay';
  senderAddr: string;
  taskStatus: string;
  targeted: number;
  aiBlocked: number;
  sent: number;
  delivered: number;
  deliveryRate: number;
  hardBounce: number;
  softBounce: number;
  bounceRate: number;
  rawOpened: number;
  rawOpenRate: number;
  realOpened: number;
  realOpenRate: number;
  openPv: number;
  clicked: number;
  clickRate: number;
  clickPv: number;
  downed: number;
  replied: number;
  replyRate: number;
  unsub: number;
  unsubRate: number;
  spam: number;
  lastStatDate: string;
}

export interface MailV2CampaignStatsResponse {
  engine: 'doris' | 'pg';
  range: MailV2StatsRange;
  sendVia: MailV2SendViaFilter;
  generatedAt: string;
  summary: {
    taskCount: number;
    targeted: number;
    aiBlocked: number;
    sent: number;
    delivered: number;
    deliveryRate: number;
    hardBounce: number;
    softBounce: number;
    bounceRate: number;
    rawOpened: number;
    rawOpenRate: number;
    realOpened: number;
    realOpenRate: number;
    clicked: number;
    clickRate: number;
    downed: number;
    replied: number;
    replyRate: number;
    unsub: number;
    unsubRate: number;
    spam: number;
  };
  channelComparison: {
    ownMailbox: MailV2CampaignQualitySummary;
    platformRelay: MailV2CampaignQualitySummary;
  };
  campaigns: MailV2CampaignTaskRow[];
}

export interface MailV2CampaignDetailResponse {
  gtid: string;
  taskName: string;
  sendVia: 'own_mailbox' | 'platform_relay';
  abVariants: Array<{
    subjectHash: string;
    subjectPreview: string;
    sent: number;
    delivered: number;
    rawOpened: number;
    rawOpenRate: number;
    realOpened: number;
    realOpenRate: number;
    clicked: number;
    clickRate: number;
    replied: number;
    replyRate: number;
    isWinner: boolean;
  }>;
}

export interface MailV2SequenceStepRow {
  stepNo: number;
  stepId: string;
  stepTitle: string;
  sent: number;
  delivered: number;
  deliveryRate: number;
  bounced: number;
  unsub: number;
  rawOpened: number;
  rawOpenRate: number;
  realOpened: number;
  realOpenRate: number;
  clicked: number;
  clickRate: number;
  replied: number;
  replyRate: number;
  replySharePct: number;
  autoStopped: number;
}

export interface MailV2SequenceMetricRow {
  seqId: string;
  seqName: string;
  sendVia: 'own_mailbox' | 'platform_relay';
  stepCount: number;
  sent: number;
  delivered: number;
  deliveryRate: number;
  bounced: number;
  unsub: number;
  rawOpened: number;
  rawOpenRate: number;
  realOpened: number;
  realOpenRate: number;
  clicked: number;
  clickRate: number;
  replied: number;
  replyRate: number;
  autoStopped: number;
  bestStepNo: number;
  bestStepTitle: string;
  steps: MailV2SequenceStepRow[];
  contactStates?: {
    enrolled: number;
    active: number;
    replied: number;
    finishedNoReply: number;
    bouncedExit: number;
    paused: number;
  };
}

export interface MailV2SequenceStatsResponse {
  engine: 'doris' | 'pg';
  range: MailV2StatsRange;
  sendVia: MailV2SendViaFilter;
  generatedAt: string;
  summary: {
    sequenceCount: number;
    sent: number;
    delivered: number;
    deliveryRate: number;
    bounced: number;
    bounceRate: number;
    unsub: number;
    rawOpened: number;
    rawOpenRate: number;
    realOpened: number;
    realOpenRate: number;
    clicked: number;
    clickRate: number;
    replied: number;
    replyRate: number;
    autoStopped: number;
  };
  sequences: MailV2SequenceMetricRow[];
}

export const getMailV2Stats = (query: MailV2StatsQuery = {}) =>
  postEnvelope<MailV2StatsResponse>('/mails-v2/stats', {
    range: query.range ?? '30d',
    ...(query.maid ? { maid: query.maid } : {}),
    ...(query.owners?.length ? { owners: query.owners } : {}),
    ...(query.refresh ? { refresh: true } : {}),
  });

export const getMailV2OmnichannelStats = (
  query: {
    range?: MailV2StatsRange;
    maid?: string;
    sendVia?: MailV2SendViaFilter;
    filterMpp?: boolean;
    owners?: string[];
    refresh?: boolean;
  } = {},
) =>
  postEnvelope<MailV2OmnichannelStatsResponse>('/mails-v2/stats/omnichannel', {
    range: query.range ?? '30d',
    ...(query.maid ? { maid: query.maid } : {}),
    sendVia: query.sendVia ?? 'all',
    filterMpp: query.filterMpp !== false,
    ...(query.owners?.length ? { owners: query.owners } : {}),
    ...(query.refresh ? { refresh: true } : {}),
  });

export const getMailV2CampaignStats = (
  query: {
    range?: MailV2StatsRange;
    maid?: string;
    sendVia?: MailV2SendViaFilter;
    keyword?: string;
    owners?: string[];
    limit?: number;
  } = {},
) =>
  postEnvelope<MailV2CampaignStatsResponse>('/mails-v2/stats/campaigns', {
    range: query.range ?? '30d',
    ...(query.maid ? { maid: query.maid } : {}),
    sendVia: query.sendVia ?? 'all',
    ...(query.keyword?.trim() ? { keyword: query.keyword.trim() } : {}),
    ...(query.owners?.length ? { owners: query.owners } : {}),
    ...(query.limit ? { limit: query.limit } : {}),
  });

export const getMailV2CampaignDetail = (query: { gtid: string; range?: MailV2StatsRange }) =>
  postEnvelope<MailV2CampaignDetailResponse>('/mails-v2/stats/campaigns/detail', {
    gtid: query.gtid,
    range: query.range ?? '30d',
  });

export const getMailV2SequenceStats = (
  query: {
    range?: MailV2StatsRange;
    maid?: string;
    sendVia?: MailV2SendViaFilter;
    owners?: string[];
    limit?: number;
  } = {},
) =>
  postEnvelope<MailV2SequenceStatsResponse>('/mails-v2/stats/sequences', {
    range: query.range ?? '30d',
    ...(query.maid ? { maid: query.maid } : {}),
    sendVia: query.sendVia ?? 'all',
    ...(query.owners?.length ? { owners: query.owners } : {}),
    ...(query.limit ? { limit: query.limit } : {}),
  });

export const getMailV2GeoCountryDomains = (query: MailV2GeoCountryDomainsQuery) =>
  postEnvelope<MailV2GeoCountryDomainsResponse>('/mails-v2/stats/geo/country', {
    range: query.range ?? '30d',
    countryCode: query.countryCode,
    ...(query.maid ? { maid: query.maid } : {}),
    ...(query.owners?.length ? { owners: query.owners } : {}),
    ...(query.limit ? { limit: query.limit } : {}),
  });

export const getMailV2StatsDigestSettings = () =>
  postEnvelope<MailV2StatsDigestSettings>('/mails-v2/stats/digest-get', {});

export const saveMailV2StatsDigestSettings = (input: MailV2StatsDigestSaveInput) =>
  postEnvelope<MailV2StatsDigestSettings>('/mails-v2/stats/digest-save', { ...input });

export const sendMailV2StatsDigestTest = (input: MailV2StatsDigestTestInput = {}) =>
  postEnvelope<MailV2StatsDigestTestResult>('/mails-v2/stats/digest-test', { ...input });

export const getMailV2TeamAccessLogs = (query: MailV2MemberAccessLogsQuery = {}) =>
  postEnvelope<MailV2MemberAccessLogsResult>('/mails-v2/stats/team-access-logs', {
    range: query.range ?? '30d',
    ...(query.actorUserid ? { actorUserid: query.actorUserid } : {}),
    action: query.action ?? 'all',
    ...(query.crossOnly ? { crossOnly: true } : {}),
    page: query.page ?? 1,
    pageSize: query.pageSize ?? 20,
  }).then(
    (res) =>
      res ?? {
        items: [],
        total: 0,
        page: query.page ?? 1,
        pageSize: query.pageSize ?? 20,
      },
  );

export const listMailV2UserAttachments = (query: MailV2UserAttachmentListQuery = {}) =>
  postEnvelope<MailV2UserAttachmentListResult>('/mails-v2/attachments', {
    ...(query.keyword?.trim() ? { keyword: query.keyword.trim() } : {}),
    ...(query.category && query.category !== 'all' ? { category: query.category } : {}),
    page: query.page ?? 1,
    pageSize: query.pageSize ?? 20,
  });

export const uploadMailV2UserAttachment = (input: MailV2UserAttachmentUploadInput) =>
  postEnvelopeFull<MailV2UserAttachmentUploadResult>(
    '/mails-v2/attachments/upload',
    { ...input },
    {
      readErrorMessage: true,
    },
  );

export const presignMailV2UserAttachment = (userAttId: string) =>
  postEnvelope<MailV2UserAttachmentPresignResult>('/mails-v2/attachments/presign', {
    userAttId,
  });

export const renameMailV2UserAttachment = (userAttId: string, filename: string) =>
  postEnvelopeFull<{ attachment: MailV2UserAttachment }>(
    '/mails-v2/attachments/rename',
    { userAttId, filename },
    { readErrorMessage: true },
  );

export const deleteMailV2UserAttachment = (userAttId: string) =>
  postEnvelopeFull<{ userAttId: string; deleted: boolean }>(
    '/mails-v2/attachments/delete',
    { userAttId },
    { readErrorMessage: true },
  );

/* ---------- Drafts & Dual-Source Recipient Autocomplete ---------- */

export interface MailV2DraftAttachmentRef {
  userAttId?: string;
  sourceMailId?: string;
  sourceAttId?: string;
  origin: 'upload' | 'library' | 'source';
  filename: string;
  contentType: string;
  sizeBytes: number;
}

export interface MailV2DraftRow {
  draftId: string;
  uid: string;
  userid: string;
  maid: string;
  mode: 'new' | 'reply' | 'replyAll' | 'forward';
  sourceMailId: string | null;
  toAddrs: string[];
  ccAddrs: string[];
  bccAddrs: string[];
  subject: string;
  html: string;
  snippet: string;
  attachments: MailV2DraftAttachmentRef[];
  appendSent: boolean;
  inReplyTo: string | null;
  referencesIds: string[];
  scheduledAt: string | null;
  scheduledTimezone: string | null;
  createdAt: string;
  updatedAt: string;
}

export interface MailV2DraftSaveInput {
  draftId?: string;
  maid?: string;
  mode?: 'new' | 'reply' | 'replyAll' | 'forward';
  sourceMailId?: string | null;
  toAddrs?: string[];
  ccAddrs?: string[];
  bccAddrs?: string[];
  subject?: string;
  html?: string;
  attachments?: MailV2DraftAttachmentRef[];
  appendSent?: boolean;
  inReplyTo?: string | null;
  referencesIds?: string[];
  scheduledAt?: string | number | null;
  scheduledTimezone?: string | null;
}

export interface MailV2DraftListQuery {
  maid?: string;
  keyword?: string;
  page?: number;
  pageSize?: number;
}

export interface MailV2DraftListResult {
  items: MailV2DraftRow[];
  total: number;
  page: number;
  pageSize: number;
}

export interface MailV2RecipientSuggestion {
  email: string;
  name: string;
  source: 'crm' | 'history' | 'both';
  messageCount: number;
  lastContactAt: string | null;
}

export const listMailV2Drafts = (query: MailV2DraftListQuery = {}) =>
  postEnvelope<MailV2DraftListResult>('/mails-v2/drafts', {
    ...(query.maid ? { maid: query.maid } : {}),
    ...(query.keyword?.trim() ? { keyword: query.keyword.trim() } : {}),
    page: query.page ?? 1,
    pageSize: query.pageSize ?? 20,
  }).then(
    (res) =>
      res ?? {
        items: [],
        total: 0,
        page: query.page ?? 1,
        pageSize: query.pageSize ?? 20,
      },
  );

export const saveMailV2Draft = (input: MailV2DraftSaveInput) =>
  postEnvelopeFull<{ draft: MailV2DraftRow }>(
    '/mails-v2/draft-save',
    { ...input },
    { readErrorMessage: true },
  );

export const getMailV2Draft = (draftId: string) =>
  postEnvelope<{ draft: MailV2DraftRow }>('/mails-v2/draft-get', { draftId });

export const deleteMailV2Draft = (draftId: string) =>
  postEnvelopeFull<{ deleted: boolean }>(
    '/mails-v2/draft-delete',
    { draftId },
    { readErrorMessage: true },
  );

export const suggestMailV2Recipients = (keyword: string, limit = 12) =>
  postEnvelope<{ items: MailV2RecipientSuggestion[] }>('/mails-v2/recipient-suggest', {
    keyword: keyword.trim(),
    limit,
  }).then((res) => res?.items ?? []);

export const resolveMailV2Contacts = (emails: string[]) =>
  postEnvelope<{ profiles: Record<string, MailV2ContactProfile> }>('/mails-v2/contacts-resolve', {
    emails,
  }).then((res) => res?.profiles ?? {});

export const getMailV2Tracking = (mailId: string, limit = 50) =>
  postEnvelope<MailV2TrackingDetail>('/mails-v2/tracking', {
    mailId,
    limit,
  });

export const REVIEW_STATUS = {
  pending: 'Awaiting review',
  confirmed: 'Confirmed',
  rejected: 'Rejected',
  needs_follow_up: 'Needs follow-up',
};

export const VERDICTS = { agree: 'Agree', disagree: 'Disagree', uncertain: 'Uncertain' };

export const ACTIONS = {
  'account.registered': 'Account created',
  'account.profile_updated': 'Profile updated',
  'account.password_changed': 'Password changed',
  'auth.login': 'Signed in',
  'auth.login_failed': 'Failed sign-in attempt',
  'auth.logout': 'Signed out',
  'patient.created': 'Patient added',
  'patient.updated': 'Patient updated',
  'patient.deleted': 'Patient deleted',
  'analysis.created': 'X-ray analysed',
  'analysis.deleted': 'Analysis deleted',
  'report.viewed': 'Result opened',
  'report.downloaded': 'PDF downloaded',
  'report.reviewed': 'Review recorded',
};

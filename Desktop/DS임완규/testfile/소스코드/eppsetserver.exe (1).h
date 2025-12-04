#pragma once

#define BUFF_SIZE	1024

// CClientSocket1 명령 대상입니다.
class COnLineTrackingDlg;

class CClientSocket1 : public CAsyncSocket
{
public:
	CClientSocket1(COnLineTrackingDlg* pDlg);
	virtual ~CClientSocket1();
	virtual void OnConnect(int nErrorCode);
	virtual void OnSend(int nErrorCode);
	virtual void OnReceive(int nErrorCode);
	virtual void OnClose(int nErrorCode);

public:
	virtual int Release( void );
private:
	CByteArray  m_buf;
	int         m_nRefs;
	BOOL        m_bKilled;

	CByteArray  m_out;
	COnLineTrackingDlg*	m_pDlg;
public:
	CByteArray* GetOutBuffer()	{return &m_out;};
};



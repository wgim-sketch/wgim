// ClientSocket.cpp : 구현 파일입니다.
//

#include "stdafx.h"
#include "OnLineTracking.h"
#include "OnLineTrackingDlg.h"
#include "ClientSocket1.h"


// CClientSocket1



CClientSocket1::CClientSocket1(COnLineTrackingDlg* pDlg)
{
	m_pDlg = pDlg;

	m_nRefs = 1;
	m_bKilled = FALSE;

	m_buf.SetSize(0);

	//set send data
	CString szData = _T("@D0101\n");
	int nBytes = szData.GetLength();
	m_out.SetSize (nBytes);
	CopyMemory(m_out.GetData(), szData, nBytes);
}

CClientSocket1::~CClientSocket1()
{
}


// CClientSocket1 멤버 함수


void CClientSocket1::OnConnect(int nErrorCode)
{
	// TODO: 여기에 특수화된 코드를 추가 및/또는 기본 클래스를 호출합니다.

	//TRACE(_T("void CClientSocket1::OnConnect(int nErrorCode)\n"));
	CString strServer;
	UINT uPort;
	this->GetSockName(strServer, uPort);

	//CString strMsg;
	//strMsg.Format(_T("Connected(%s, %d)..."), (LPCTSTR)strServer, uPort);
	//AfxMessageBox(strMsg);


	AsyncSelect(FD_WRITE | FD_CLOSE);
	CAsyncSocket::OnConnect(nErrorCode);
}


void CClientSocket1::OnSend(int nErrorCode)
{
	//TRACE(_T("void CClientSocket1::OnSend(int nErrorCode)\n"));
	try
	{
		if(m_out.GetSize() > 0)	{
			//////////////////////////////////////////////////////////
 			int nBytes = Send( m_out.GetData(), m_out.GetSize() );

			//CString strMsg;
			//strMsg.Format(_T("Send Data %d Bytes ----------------->"), nBytes);
			//m_pDlg->Debug(strMsg);
 

			if ( nBytes == SOCKET_ERROR )
			{
				if ( GetLastError() != WSAEWOULDBLOCK )
				{
 
					ShutDown(  );
				}
				else	{
 
					AsyncSelect( FD_WRITE | FD_CLOSE );
				}
			}
			else if ( nBytes < m_out.GetSize() )
			{
				// still got some left....
 
				if(nBytes > 0)	{
 
					m_out.RemoveAt( 0, nBytes );
				}
				AsyncSelect( FD_WRITE | FD_CLOSE );
			}
			else
			{
				m_out.RemoveAt( 0, nBytes );
				AsyncSelect( FD_READ | FD_CLOSE );
			}
		}
		else	{
			AsyncSelect( FD_READ | FD_CLOSE );
		}
	}
	catch(...)
	{
	}
	// TODO: 여기에 특수화된 코드를 추가 및/또는 기본 클래스를 호출합니다.
	CAsyncSocket::OnSend(nErrorCode);
}


void CClientSocket1::OnReceive(int nErrorCode)
{
	// TODO: 여기에 특수화된 코드를 추가 및/또는 기본 클래스를 호출합니다.
	//TRACE(_T("void CClientSocket1::OnReceive(int nErrorCode)\n"));

	try
	{
		BYTE* szData = new BYTE[BUFF_SIZE];
		const int nBuflen = BUFF_SIZE;

		int nBytes = Receive( szData, nBuflen );
 
		//CString strMsg;
		//strMsg.Format(_T("Recv Data %d Bytes <-----------------"), nBytes);
		//m_pDlg->Debug(strMsg);

		if ( nBytes != SOCKET_ERROR )
		{
			int Size = m_buf.GetSize();
			m_buf.SetSize ( Size + nBytes);
			CopyMemory(m_buf.GetData() + Size, szData, nBytes);

			if(m_pDlg->Update1(m_buf) > 0)	{
				//this->Close();
				ShutDown( both );
			}
			else AsyncSelect(FD_READ | FD_CLOSE);
 		}
		else
		{
			nBytes = GetLastError();

			// couldn't allocate request object....
			ShutDown( both );
			//m_bKilled = TRUE;
			//Release();
		}
 
		SAFE_DELETE_ARRAY(szData);
	}
	catch(...)
	{
	}

	CAsyncSocket::OnReceive(nErrorCode);
}


void CClientSocket1::OnClose(int nErrorCode)
{
	// TODO: 여기에 특수화된 코드를 추가 및/또는 기본 클래스를 호출합니다.
	TRACE(_T("void CClientSocket1::OnClose(int nErrorCode)\n"));

	m_bKilled = TRUE;
	CAsyncSocket::OnClose(nErrorCode);
	Release();
}

int CClientSocket1::Release( void )
{
	int nRefs = --m_nRefs;

	if ( nRefs == 0 )	{
		TRACE(_T("void CClientSocket1::Release delete this \n"));
		delete this;
	}
	return nRefs;
}


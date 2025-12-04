package com.mpc.wavem.controller;

import java.io.FileInputStream;
import java.io.FileNotFoundException;
import java.io.IOException;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;

import javax.servlet.http.HttpServletRequest;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Controller;
import org.springframework.ui.Model;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestMethod;
import org.springframework.web.bind.annotation.ResponseBody;
import org.springframework.web.servlet.ModelAndView;

import com.mpc.wavem.service.HomeService;
import com.mpc.wavem.vo.Home;
import com.mpc.wavem.vo.Obstacle;

/**
 * Handles requests for the application home page.
 */
@Controller
public class HomeController {

	private static final Logger logger = LoggerFactory.getLogger(HomeController.class);

	@Autowired
	private HomeService homeService;

	/**
	 * Simply selects the home view to render by returning its name.
	 * 
	 * @throws FileNotFoundException
	 */
	@SuppressWarnings("resource")
	@RequestMapping(value = "/", method = RequestMethod.GET)
	public ModelAndView home(Locale locale, Model model) throws FileNotFoundException {

		ModelAndView view = new ModelAndView();
		try {
			//String filePath = "D:/Data/CurrentMsg.txt";
//			String filePath = "/home/ubuntu/projects/project/work-space/Data/CurrentMsg.txt";
			String filePath = "G:/KRRI/01.RMS/Data/CurrentMsg.txt";
			FileInputStream fileStream = null;

			fileStream = new FileInputStream(filePath);

			byte[] readBuffer = new byte[fileStream.available()];
			while (fileStream.read(readBuffer) != -1) {
			}
			String pathText = new String(readBuffer);

			String[] pathList = pathText.split(";");
			Map<String, String> pathListResult = new HashMap();

			for (int i = 0; i < pathList.length; i++) {

				if (pathList[i].indexOf(" _PathResponse") > -1) {
					String id = pathList[i].substring(pathList[i].indexOf("id"), pathList[i].indexOf(" _PathResponse"));
					id = id.substring(id.indexOf(" ") + 1);

					String path = pathList[i].substring(pathList[i].indexOf("\n ") + 2);

					pathListResult.put(id, path);
				}
			}

			fileStream.close();
			view.addObject("pathList", pathListResult);

		} catch (IOException e) {
			// TODO Auto-generated catch block
			e.printStackTrace();
		}
		view.setViewName("/home");
		return view;
	}

	@ResponseBody
	@RequestMapping(value="/drawPath.do", method=RequestMethod.POST)
	public List<Map<String, String>> drawPath(HttpServletRequest request){
		List<Map<String, String>> result = new ArrayList<Map<String, String>>(); 
		try {
			//String filePath = "D:/Data/CurrentMsg.txt";
			String filePath = "/home/ubuntu/projects/project/work-space/Data/CurrentMsg.txt";
			FileInputStream fileStream = null;
			
			fileStream = new FileInputStream(filePath);
		
		
			byte[] readBuffer = new byte[fileStream.available()];
			while(fileStream.read(readBuffer) != -1) {}
			String pathText = new String(readBuffer);
			
			String[] pathList = pathText.split(";");
			
			for(int i=0; i<pathList.length; i++) {
				
				if(pathList[i].indexOf(" _PathResponse") > -1) {
					Map<String, String> pathListResult = new HashMap();
					String id = pathList[i].substring(pathList[i].indexOf("id"), pathList[i].indexOf(" _PathResponse"));
					id = id.substring(id.indexOf(" ")+1);
					String path = pathList[i].substring(pathList[i].indexOf("\n"));

					pathListResult.put("id", id);
					pathListResult.put("path", path);
					result.add(pathListResult);
				}
				
			}
			
			fileStream.close();
			
		} catch (IOException e) {
			// TODO Auto-generated catch block
			e.printStackTrace();
		}
		return result;		
	}

	@ResponseBody
	@RequestMapping(value = "/drawRobot.do", method = RequestMethod.POST)
	public List<Map<String, String>> drawRobot(HttpServletRequest request) {
		List<Map<String, String>> result = new ArrayList<Map<String, String>>();
		try {
			String filePath = "D:/Data/robotPath.txt";
			// String filePath =
			// "/home/ubuntu/projects/project/work-space/Data/robotPath.txt";
			FileInputStream fileStream = null;
			fileStream = new FileInputStream(filePath);

			byte[] readBuffer = new byte[fileStream.available()];
			while (fileStream.read(readBuffer) != -1) {
			}
			String pathText = new String(readBuffer);

			String[] pathList = pathText.split(";");

			for (int i = 0; i < pathList.length; i++) {
				Map<String, String> pathListResult = new HashMap();
				String[] TextContent = pathList[i].split(" ");

				pathListResult.put("id", TextContent[1]);
				if (TextContent.length > 2) {
					pathListResult.put("path", TextContent[2] + " " + TextContent[3]);
				}
				result.add(pathListResult);
			}

			fileStream.close();

		} catch (IOException e) {
			// TODO Auto-generated catch block
			e.printStackTrace();
		}
		return result;
	}

	@ResponseBody
	@RequestMapping(value = "/ajaxDrawPath", method = RequestMethod.POST)
	public List<Map<String, String>> ajaxDrawPath(HttpServletRequest request) {

		List<Home> resultList = homeService.getRouteDataList();
		
		logger.debug("ajaxDrawPath ȣ��");
		
		List<Map<String, String>> result = new ArrayList<Map<String, String>>(); 
		
		for(int i=0; i<resultList.size(); i++) {
			Map<String, String> pathListResult = new HashMap();
			//String id = resultList[i].substring(pathList[i].indexOf("id"), pathList[i].indexOf(" _PathResponse"));
			
			String id = resultList.get(i).getRobot_id();				
			String path = resultList.get(i).getRoute_msg();

			pathListResult.put("id", id);
			pathListResult.put("path", path);
			result.add(pathListResult);
		}
		
		return result;
	}
	
	@ResponseBody
	@RequestMapping(value = "/ajaxDrawObstacle", method = RequestMethod.POST)
	public List<Map<String, String>> ajaxDrawObstacle(HttpServletRequest request) {

		List<Obstacle> resultList = homeService.getObstacleAllList();
		
		logger.debug("ajaxDrawPath ȣ��");
		
		List<Map<String, String>> result = new ArrayList<Map<String, String>>(); 
		
		for(int i=0; i<resultList.size(); i++) {
			Map<String, String> pathListResult = new HashMap();
			//String id = resultList[i].substring(pathList[i].indexOf("id"), pathList[i].indexOf(" _PathResponse"));
			
			String obstacle_id = Integer.toString(resultList.get(i).getObstacle_idx());			
			String obstacle_pos = resultList.get(i).getObstacle_pos();

			pathListResult.put("obstacle_id", obstacle_id);
			pathListResult.put("obstacle_pos", obstacle_pos);
			result.add(pathListResult);
		}
		
		return result;
	}
}
